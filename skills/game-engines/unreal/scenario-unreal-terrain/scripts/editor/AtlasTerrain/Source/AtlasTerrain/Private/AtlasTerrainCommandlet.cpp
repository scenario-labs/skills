#include "AtlasTerrainCommandlet.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "FileHelpers.h"
#include "GameFramework/PlayerStart.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpressionComponentMask.h"
#include "Materials/MaterialExpressionConstant3Vector.h"
#include "Materials/MaterialExpressionLinearInterpolate.h"
#include "Materials/MaterialExpressionMultiply.h"
#include "Materials/MaterialExpressionSubtract.h"
#include "Materials/MaterialExpressionTextureSample.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/SecureHash.h"
#include "Serialization/JsonSerializer.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, AtlasTerrain)
DEFINE_LOG_CATEGORY_STATIC(LogAtlasTerrain, Log, All);

namespace
{
using FObject = TSharedPtr<FJsonObject>;
using FArray = TArray<TSharedPtr<FJsonValue>>;
const FName OwnerTag(TEXT("AtlasTerrainEditor_v1"));
const FString MapPath(TEXT("/Game/AtlasDemo/World"));

bool Fail(const FString& Why)
{
	UE_LOG(LogAtlasTerrain, Error, TEXT("%s"), *Why);
	return false;
}

bool Vector3(const FArray& Values, FVector& Out)
{
	if (Values.Num() != 3)
	{
		return false;
	}
	for (int32 I = 0; I < 3; ++I)
	{
		if (!Values[I]->TryGetNumber(Out[I]) || !FMath::IsFinite(Out[I]))
		{
			return false;
		}
	}
	return true;
}

bool Vector3(const FObject& Obj, const TCHAR* Key, FVector& Out)
{
	const FArray* Values = nullptr;
	return Obj->TryGetArrayField(Key, Values) && Vector3(*Values, Out);
}

bool ReadBytes(const FString& Folder, const FString& Leaf, int32 Count, TArray<uint8>& Bytes)
{
	const FString File = Folder / Leaf;
	return !Leaf.IsEmpty() && Leaf == FPaths::GetCleanFilename(Leaf) && !Leaf.Contains(TEXT(":"))
		&& IFileManager::Get().FileSize(*File) == Count && FFileHelper::LoadFileToArray(Bytes, *File)
		&& Bytes.Num() == Count;
}

struct FGroup
{
	UStaticMesh* Mesh = nullptr;
	USkeletalMesh* Skeletal = nullptr;
	TArray<FTransform> Instances;
};

FName Finish(FMD5& Digest, const TCHAR* Prefix)
{
	uint8 Hash[16];
	Digest.Final(Hash);
	return FName(*(FString(Prefix) + BytesToHex(Hash, UE_ARRAY_COUNT(Hash))));
}

void AddText(FMD5& Digest, const FString& Text)
{
	FTCHARToUTF8 Utf8(*Text);
	Digest.Update(reinterpret_cast<const uint8*>(Utf8.Get()), Utf8.Length() + 1);
}

struct FTile
{
	FString Id;
	FName Tag;
	FName GeometryKey, SurfaceKey, PropsKey;
	FVector Origin, Scale, Color, Secondary;
	int32 Width = 0, Height = 0;
	TArray<uint16> Samples;
	TArray<FColor> Channels;
	UMaterialInterface* Material = nullptr;
	TArray<FGroup> Groups;

	bool Read(const FObject& Data, const FString& Folder)
	{
		FString File;
		if (!Data.IsValid() || !Data->TryGetStringField(TEXT("id"), Id) || Id.IsEmpty() || Id.Len() > 80
			|| !Data->TryGetNumberField(TEXT("width"), Width) || !Data->TryGetNumberField(TEXT("height"), Height)
			|| Width < 64 || Height < 64 || Width > 2017 || Height > 2017 || (Width - 1) % 63 || (Height - 1) % 63
			|| !Data->TryGetStringField(TEXT("file"), File) || !Vector3(Data, TEXT("origin_cm"), Origin)
			|| !Vector3(Data, TEXT("scale_cm"), Scale) || Scale.GetMin() <= 0 || !Vector3(Data, TEXT("color"), Color))
		{
			return Fail(TEXT("Expected tile id, 63n+1 resolution, file, origin_cm, positive scale_cm and linear color"));
		}
		Tag = FName(*(TEXT("Tile_") + Id));
		TArray<uint8> Bytes;
		const int32 N = Width * Height;
		if (!ReadBytes(Folder, File, N * 2, Bytes))
		{
			return Fail(TEXT("Missing or incorrectly sized R16 file: ") + File);
		}
		FMD5 Geometry;
		const double Grid[] = {double(Width), double(Height), Origin.X, Origin.Y, Origin.Z, Scale.X, Scale.Y, Scale.Z};
		Geometry.Update(reinterpret_cast<const uint8*>(Grid), sizeof(Grid));
		Geometry.Update(Bytes.GetData(), Bytes.Num());
		GeometryKey = Finish(Geometry, TEXT("Grid1_"));
		Samples.SetNumUninitialized(N);
		for (int32 I = 0; I < N; ++I)
		{
			Samples[I] = Bytes[I * 2] | (uint16(Bytes[I * 2 + 1]) << 8);
		}

		FMD5 Surface;
		FString Asset;
		if (Data->TryGetStringField(TEXT("material"), Asset) && !Asset.IsEmpty())
		{
			Material = LoadObject<UMaterialInterface>(nullptr, *Asset);
			if (!Material)
			{
				return Fail(TEXT("Cannot load landscape material ") + Asset);
			}
			AddText(Surface, Material->GetPathName());
		}
		const FObject* Masks = nullptr;
		if (!Material)
		{
			if (!Data->TryGetObjectField(TEXT("masks"), Masks) || !Vector3(Data, TEXT("secondary_color"), Secondary))
			{
				return Fail(TEXT("Expected masks and secondary_color for generated material"));
			}
			const double Palette[] = {Color.X, Color.Y, Color.Z, Secondary.X, Secondary.Y, Secondary.Z};
			Surface.Update(reinterpret_cast<const uint8*>(Palette), sizeof(Palette));
			TArray<uint8> Values;
			Channels.Init(FColor(0, 0, 0, 255), N);
			auto ReadChannel = [&](const TCHAR* Key, uint8 FColor::* Member)
			{
				FString MaskFile;
				if (!(*Masks)->TryGetStringField(Key, MaskFile) || !ReadBytes(Folder, MaskFile, N, Values))
				{
					return Fail(FString::Printf(TEXT("Missing or incorrectly sized %s mask for %s"), Key, *Id));
				}
				Surface.Update(Values.GetData(), N);
				for (int32 I = 0; I < N; ++I)
				{
					Channels[I].*Member = Values[I];
				}
				return true;
			};
			if (!ReadChannel(TEXT("Rock"), &FColor::R) || !ReadChannel(TEXT("Trail"), &FColor::G)
				|| !ReadChannel(TEXT("Biome"), &FColor::B))
			{
				return false;
			}
		}
		SurfaceKey = Finish(Surface, TEXT("Paint1_"));

		FMD5 Decoration;
		const FArray* GroupList = nullptr;
		if (Data->TryGetArrayField(TEXT("instances"), GroupList))
		{
			for (const auto& Entry : *GroupList)
			{
				const FObject Obj = Entry->AsObject();
				const FArray* Items = nullptr;
				if (!Obj || !Obj->TryGetArrayField(TEXT("transforms"), Items) || !Obj->TryGetStringField(TEXT("mesh"), Asset))
				{
					return Fail(TEXT("Expected mesh and transforms"));
				}
				bool bSkeletal = false;
				Obj->TryGetBoolField(TEXT("skeletal"), bSkeletal);
				FGroup& Group = Groups.AddDefaulted_GetRef();
				if (bSkeletal)
				{
					Group.Skeletal = LoadObject<USkeletalMesh>(nullptr, *Asset);
				}
				else
				{
					Group.Mesh = LoadObject<UStaticMesh>(nullptr, *Asset);
				}
				if (!Group.Skeletal && !Group.Mesh)
				{
					return Fail(TEXT("Cannot load tree or prop ") + Asset);
				}
				AddText(Decoration, bSkeletal ? Group.Skeletal->GetPathName() : Group.Mesh->GetPathName());
				const int32 Count = Items->Num();
				Decoration.Update(reinterpret_cast<const uint8*>(&Count), sizeof(Count));
				for (const auto& Item : *Items)
				{
					const FArray& T = Item->AsArray();
					double V[5];
					for (int32 I = 0; I < 5; ++I)
					{
						if (T.Num() != 5 || !T[I]->TryGetNumber(V[I]) || !FMath::IsFinite(V[I]) || (I == 4 && V[I] <= 0))
						{
							return Fail(TEXT("Transform requires [x,y,z,yaw,positive scale]"));
						}
					}
					Decoration.Update(reinterpret_cast<const uint8*>(V), sizeof(V));
					Group.Instances.Emplace(FRotator(0, V[3], 0), FVector(V[0], V[1], V[2]), FVector(V[4]));
				}
			}
		}
		PropsKey = Finish(Decoration, TEXT("Props1_"));
		return true;
	}
};

template<typename T>
T* Expression(UMaterial* Material)
{
	T* Node = NewObject<T>(Material);
	Material->GetExpressionCollection().AddExpression(Node);
	return Node;
}

UMaterial* Surface(AActor* Outer, const FVector& Color, const FTile* Tile = nullptr)
{
	UMaterial* Material = NewObject<UMaterial>(Outer, NAME_None, RF_Transactional);
	auto Constant = [Material](FVector Value)
	{
		auto* Node = Expression<UMaterialExpressionConstant3Vector>(Material);
		Node->Constant = FLinearColor(Value.X, Value.Y, Value.Z);
		return Node;
	};
	auto* Data = Material->GetEditorOnlyData();
	if (Tile && Tile->Channels.Num())
	{
		UTexture2D* Paint = NewObject<UTexture2D>(Outer, NAME_None, RF_Transactional);
		Paint->SRGB = false;
		Paint->NeverStream = true;
		Paint->CompressionSettings = TC_VectorDisplacementmap;
		Paint->AddressX = TA_Clamp;
		Paint->AddressY = TA_Clamp;
		Paint->Source.Init(Tile->Width, Tile->Height, 1, 1, TSF_BGRA8, reinterpret_cast<const uint8*>(Tile->Channels.GetData()));
		Paint->PostEditChange();
		auto* Offset = Expression<UMaterialExpressionSubtract>(Material);
		Offset->A.Expression = Expression<UMaterialExpressionWorldPosition>(Material);
		Offset->B.Expression = Constant(Tile->Origin - Tile->Scale * 0.5);
		auto* XY = Expression<UMaterialExpressionComponentMask>(Material);
		XY->Input.Expression = Offset;
		XY->R = XY->G = true;
		auto* UV = Expression<UMaterialExpressionMultiply>(Material);
		UV->A.Expression = XY;
		auto* RG = Expression<UMaterialExpressionComponentMask>(Material);
		RG->Input.Expression = Constant(FVector(1. / (Tile->Scale.X * Tile->Width), 1. / (Tile->Scale.Y * Tile->Height), 0));
		RG->R = RG->G = true;
		UV->B.Expression = RG;
		auto* Sample = Expression<UMaterialExpressionTextureSample>(Material);
		Sample->Texture = Paint;
		Sample->SamplerType = SAMPLERTYPE_LinearColor;
		Sample->Coordinates.Expression = UV;
		auto Blend = [&](UMaterialExpression* Base, FVector Tint, int32 Channel)
		{
			auto* Mix = Expression<UMaterialExpressionLinearInterpolate>(Material);
			Mix->A.Expression = Base;
			Mix->B.Expression = Constant(Tint);
			Mix->Alpha.Connect(Channel, Sample);
			return Mix;
		};
		auto* Biome = Blend(Constant(Color), Tile->Secondary, 3);
		auto* Rock = Blend(Biome, FVector(0.16, 0.15, 0.14), 1);
		Data->BaseColor.Expression = Blend(Rock, FVector(0.29, 0.19, 0.095), 2);
	}
	else
	{
		Data->BaseColor.Expression = Constant(Color);
	}
	Material->PostEditChange();
	return Material;
}

void Props(UWorld* World, const FTile& Tile)
{
	if (Tile.Groups.IsEmpty())
	{
		return;
	}
	AActor* Actor = World->SpawnActor<AActor>();
	Actor->SetActorLabel(TEXT("Props_") + Tile.Id);
	Actor->Tags = { OwnerTag, Tile.Tag, Tile.PropsKey };
	USceneComponent* Root = NewObject<USceneComponent>(Actor);
	Actor->SetRootComponent(Root);
	Root->SetMobility(EComponentMobility::Static);
	Actor->AddInstanceComponent(Root);
	Root->RegisterComponent();
	for (const FGroup& Group : Tile.Groups)
	{
		if (Group.Mesh)
		{
			auto* ISM = NewObject<UInstancedStaticMeshComponent>(Actor);
			ISM->SetupAttachment(Root);
			ISM->SetMobility(EComponentMobility::Static);
			ISM->SetStaticMesh(Group.Mesh);
			ISM->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Actor->AddInstanceComponent(ISM);
			ISM->RegisterComponent();
			ISM->AddInstances(Group.Instances, false, true, false);
		}
		else
		{
			for (const FTransform& Transform : Group.Instances)
			{
				auto* Mesh = NewObject<USkeletalMeshComponent>(Actor);
				Mesh->SetupAttachment(Root);
				Mesh->SetRelativeTransform(Transform);
				Mesh->SetSkeletalMeshAsset(Group.Skeletal);
				Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				Mesh->SetComponentTickEnabled(false);
				Actor->AddInstanceComponent(Mesh);
				Mesh->RegisterComponent();
			}
		}
	}
}

bool Import(UWorld* World, FTile& Tile)
{
	auto* Land = World->SpawnActor<ALandscape>(Tile.Origin, FRotator::ZeroRotator);
	if (!Land)
	{
		return Fail(TEXT("Landscape spawn failed"));
	}
	Land->Tags = { OwnerTag, Tile.Tag, Tile.GeometryKey, Tile.SurfaceKey };
	Land->SetActorLabel(TEXT("Land_") + Tile.Id);
	Land->SetActorRelativeScale3D(Tile.Scale);
	Land->LandscapeMaterial = Tile.Material ? Tile.Material : Surface(Land, Tile.Color, &Tile);
	TMap<FGuid, TArray<uint16>> Heights;
	Heights.Add(FGuid(), MoveTemp(Tile.Samples));
	TMap<FGuid, TArray<FLandscapeImportLayerInfo>> Weights;
	Weights.Add(FGuid(), TArray<FLandscapeImportLayerInfo>());
	Land->Import(FGuid::NewGuid(), 0, 0, Tile.Width - 1, Tile.Height - 1, 1, 63, Heights, nullptr,
		Weights, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
	ULandscapeInfo* Info = Land->GetLandscapeInfo();
	if (!Info)
	{
		return Fail(TEXT("Landscape creation failed: ") + Tile.Id);
	}
	Info->UpdateLayerInfoMap(Land);
	UE_LOG(LogAtlasTerrain, Display, TEXT("Imported %s %s"), *Tile.Id, *Land->GetLandscapeGuid().ToString());
	return true;
}

void Daylight(UWorld* World)
{
	auto* Sun = World->SpawnActor<ADirectionalLight>(FVector(0, 0, 50000), FRotator(-38, 140, 0));
	auto* Light = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetAtmosphereSunLight(true);
	Light->SetIntensity(10.f);
	World->SpawnActor<ASkyAtmosphere>();
	auto* Fill = World->SpawnActor<ASkyLight>();
	Fill->GetLightComponent()->SetMobility(EComponentMobility::Movable);
	Fill->GetLightComponent()->SetRealTimeCapture(true);
}

bool Sea(UWorld* World, const FVector& Origin, const FVector& Scale)
{
	UStaticMesh* Plane = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	if (!Plane)
	{
		return Fail(TEXT("Missing engine plane"));
	}
	auto* Ocean = World->SpawnActor<AStaticMeshActor>(Origin, FRotator::ZeroRotator);
	Ocean->SetActorLabel(TEXT("Sea"));
	Ocean->Tags = { OwnerTag, FName(TEXT("Sea")) };
	auto* Mesh = Ocean->GetStaticMeshComponent();
	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetStaticMesh(Plane);
	Mesh->SetWorldScale3D(Scale);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	Mesh->SetMaterial(0, Surface(Ocean, FVector(0.026, 0.135, 0.19)));
	Mesh->SetMobility(EComponentMobility::Static);
	return true;
}

bool Verify(UWorld* World, const FArray& Points, const FVector& Start)
{
	int32 Samples = 0;
	double Worst = 0;
	auto Probe = [&](const FVector& P, bool bCheckHeight)
	{
		FHitResult Hit;
		const FVector Up(0, 0, 50000);
		if (!World->LineTraceSingleByChannel(Hit, P + Up, P - Up, ECC_Visibility) ||
			!Cast<ALandscape>(Hit.GetActor()) || Hit.ImpactNormal.Z < 0.71)
		{
			return Fail(TEXT("Missing or steep ground at ") + P.ToString() + TEXT(", normal ") + Hit.ImpactNormal.ToString());
		}
		if (bCheckHeight)
		{
			Worst = FMath::Max(Worst, FMath::Abs(P.Z - Hit.ImpactPoint.Z));
			if (Worst > 5)
			{
				return Fail(FString::Printf(TEXT("At %s expected and actual ground differ by %.2f cm"), *P.ToString(), Worst));
			}
		}
		const FVector Center = Hit.ImpactPoint + FVector(0, 0, 110);
		if (World->OverlapBlockingTestByChannel(Center, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(42, 96)))
		{
			return Fail(TEXT("Blocked capsule at ") + Center.ToString());
		}
		++Samples;
		return true;
	};
	if (!Probe(Start - FVector(0, 0, 110), true))
	{
		return false;
	}
	FVector Last = FVector::ZeroVector;
	for (int32 I = 0; I < Points.Num(); ++I)
	{
		FVector P;
		if (!Vector3(Points[I]->AsArray(), P) || !Probe(P, true))
		{
			return false;
		}
		if (I > 0)
		{
			const int32 Steps = FMath::CeilToInt(FVector::Dist2D(P, Last) / 50.);
			for (int32 J = 1; J < Steps; ++J)
			{
				if (!Probe(FMath::Lerp(Last, P, double(J) / Steps), false))
				{
					return false;
				}
			}
		}
		Last = P;
	}
	UE_LOG(LogAtlasTerrain, Display, TEXT("Verified %d capsule positions, worst vertex error %.3f cm"), Samples, Worst);
	return true;
}

bool Run(const FString& Spec, bool bVerify)
{
	FObject Data;
	FString Input;
	if (!FFileHelper::LoadFileToString(Input, *Spec) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Input), Data))
	{
		return Fail(TEXT("Supply -Spec=<absolute path to world.json>"));
	}
	const FArray* TileList = nullptr;
	const FArray* Crossing = nullptr;
	FVector Start;
	if (!Data->TryGetArrayField(TEXT("tiles"), TileList) || TileList->Num() == 0
		|| !Data->TryGetArrayField(TEXT("crossing_cm"), Crossing) || Crossing->Num() < 2 || !Vector3(Data, TEXT("start_cm"), Start))
	{
		return Fail(TEXT("Expected tiles, crossing_cm and start_cm"));
	}
	FVector End;
	if (!Vector3(Crossing->Last()->AsArray(), End))
	{
		return Fail(TEXT("Expected crossing endpoint in centimeters"));
	}
	const FRotator Facing(0, (End - Start).Rotation().Yaw, 0);
	TArray<FTile> Tiles;
	TSet<FName> Tags;
	for (const auto& Entry : *TileList)
	{
		FTile& Tile = Tiles.AddDefaulted_GetRef();
		if (!Tile.Read(Entry->AsObject(), FPaths::GetPath(Spec)))
		{
			return false;
		}
		if (Tags.Contains(Tile.Tag))
		{
			return Fail(TEXT("Duplicate tile ") + Tile.Id);
		}
		Tags.Add(Tile.Tag);
	}

	const FString File = FPackageName::LongPackageNameToFilename(MapPath, FPackageName::GetMapPackageExtension());
	const bool bNew = !IFileManager::Get().FileExists(*File);
	if (bNew && (bVerify || FPackageName::DoesPackageExist(MapPath)))
	{
		return Fail(TEXT("Expected a demo map at ") + MapPath);
	}
	UWorld* World = bNew ? UEditorLoadingAndSavingUtils::NewBlankMap(false) : UEditorLoadingAndSavingUtils::LoadMap(File);
	if (!World)
	{
		return Fail(TEXT("Could not open demo map"));
	}
	APlayerStart* Spawn = nullptr;
	AActor* Ocean = nullptr;
	TMap<FName, ALandscape*> Existing;
	TMap<FName, AActor*> Decorations;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (!It->ActorHasTag(OwnerTag))
		{
			continue;
		}
		if (APlayerStart* Found = Cast<APlayerStart>(*It))
		{
			Spawn = Found;
		}
		else if (It->ActorHasTag(TEXT("Sea")))
		{
			Ocean = *It;
		}
		else if (It->Tags.Num() >= 2)
		{
			const FName TileTag = It->Tags[1];
			if (!Tags.Contains(TileTag))
			{
				return Fail(TEXT("Provide the complete tile list. Refusing to remove a region."));
			}
			if (ALandscape* FoundLand = Cast<ALandscape>(*It))
			{
				Existing.Add(TileTag, FoundLand);
			}
			else
			{
				Decorations.Add(TileTag, *It);
			}
		}
	}
	if (!bNew && !Spawn)
	{
		return Fail(TEXT("Refusing to overwrite an unrelated level at ") + MapPath);
	}
	if (bNew)
	{
		Daylight(World);
		Spawn = World->SpawnActor<APlayerStart>(Start, Facing);
		Spawn->Tags.Add(OwnerTag);
	}
	bool bChanged = bNew;
	FBox Bounds(ForceInit);
	for (FTile& Tile : Tiles)
	{
		Bounds += Tile.Origin;
		Bounds += Tile.Origin + Tile.Scale * FVector(Tile.Width - 1, Tile.Height - 1, 0);
		ALandscape* Previous = Existing.FindRef(Tile.Tag);
		AActor* Decoration = Decorations.FindRef(Tile.Tag);
		const bool bKeepLand = Previous && Previous->ActorHasTag(Tile.GeometryKey);
		const bool bKeepSurface = bKeepLand && Previous->ActorHasTag(Tile.SurfaceKey) && Previous->LandscapeMaterial;
		const bool bKeepProps = Decoration ? Decoration->ActorHasTag(Tile.PropsKey) : Tile.Groups.IsEmpty();
		if (bVerify && (!bKeepSurface || !bKeepProps))
		{
			return Fail(TEXT("Missing or stale tile ") + Tile.Id);
		}
		if (bKeepLand)
		{
			if (!bKeepSurface)
			{
				Previous->LandscapeMaterial = Tile.Material ? Tile.Material : Surface(Previous, Tile.Color, &Tile);
				FPropertyChangedEvent Event(FindFieldChecked<FProperty>(Previous->GetClass(), TEXT("LandscapeMaterial")));
				Previous->PostEditChangeProperty(Event);
				Previous->Tags.SetNum(3);
				Previous->Tags.Add(Tile.SurfaceKey);
				UE_LOG(LogAtlasTerrain, Display, TEXT("Updated surface %s"), *Tile.Id);
				bChanged = true;
			}
			UE_LOG(LogAtlasTerrain, Display, TEXT("Reused %s %s"), *Tile.Id, *Previous->GetLandscapeGuid().ToString());
		}
		else
		{
			if (Previous && !World->EditorDestroyActor(Previous, true))
			{
				return Fail(TEXT("Cannot replace ") + Tile.Id);
			}
			if (!Import(World, Tile))
			{
				return false;
			}
			bChanged = true;
		}
		if (!bKeepProps)
		{
			if (Decoration && !World->EditorDestroyActor(Decoration, true))
			{
				return Fail(TEXT("Cannot remove props for ") + Tile.Id);
			}
			Props(World, Tile);
			UE_LOG(LogAtlasTerrain, Display, TEXT("Updated decoration %s"), *Tile.Id);
			bChanged = true;
		}
		else if (bVerify && Decoration)
		{
			int32 StaticCount = 0, SkeletalCount = 0;
			for (UActorComponent* Component : Decoration->GetComponents())
			{
				if (auto* ISM = Cast<UInstancedStaticMeshComponent>(Component))
				{
					if (ISM->GetStaticMesh()) { StaticCount += ISM->GetInstanceCount(); }
				}
				else if (auto* Mesh = Cast<USkeletalMeshComponent>(Component))
				{
					if (Mesh->GetSkeletalMeshAsset()) { ++SkeletalCount; }
				}
			}
			UE_LOG(LogAtlasTerrain, Display, TEXT("%s: %d static, %d skeletal"), *Tile.Id, StaticCount, SkeletalCount);
			for (const FGroup& Group : Tile.Groups)
			{
				(Group.Mesh ? StaticCount : SkeletalCount) -= Group.Instances.Num();
			}
			if (StaticCount || SkeletalCount)
			{
				return Fail(TEXT("Unexpected decoration count for ") + Tile.Id);
			}
		}
	}

	double Level = 0;
	const bool bSea = Data->TryGetNumberField(TEXT("sea_level_cm"), Level);
	FVector Origin = Bounds.GetCenter();
	Origin.Z = Level;
	const FVector Scale(Bounds.GetSize().X / 50., Bounds.GetSize().Y / 50., 1);
	const bool bSeaChanged = bSea != (Ocean != nullptr) || (Ocean &&
		(!Ocean->GetActorLocation().Equals(Origin, 0.1) || !Ocean->GetActorScale3D().Equals(Scale, 0.01)));
	const bool bMoved = !Spawn->GetActorLocation().Equals(Start, 0.1) || !Spawn->GetActorRotation().Equals(Facing, 0.01);
	if (bVerify)
	{
		if (bSeaChanged || bMoved)
		{
			return Fail(TEXT("Stale sea or player start"));
		}
		return Verify(World, *Crossing, Start);
	}
	if (bMoved)
	{
		Spawn->SetActorLocationAndRotation(Start, Facing);
		bChanged = true;
	}
	if (bSeaChanged)
	{
		if (Ocean && !World->EditorDestroyActor(Ocean, true))
		{
			return Fail(TEXT("Cannot update the demo sea"));
		}
		if (bSea && !Sea(World, Origin, Scale))
		{
			return false;
		}
		bChanged = true;
	}
	if (!bChanged)
	{
		UE_LOG(LogAtlasTerrain, Display, TEXT("No changes, skipped map save"));
		return true;
	}
	return UEditorLoadingAndSavingUtils::SaveMap(World, MapPath) || Fail(TEXT("Could not save ") + MapPath);
}
}

UAtlasTerrainCommandlet::UAtlasTerrainCommandlet()
{
	IsClient = false;
	IsServer = false;
	IsEditor = true;
	LogToConsole = true;
}

int32 UAtlasTerrainCommandlet::Main(const FString& Params)
{
	FString Spec;
	FParse::Value(*Params, TEXT("Spec="), Spec);
	return Run(Spec, FParse::Param(*Params, TEXT("Verify"))) ? 0 : 1;
}
