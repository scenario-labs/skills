#include "AtlasWalkMode.h"
#include "AtlasWalker.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, AtlasWalk, "AtlasWalk");

AAtlasWalkMode::AAtlasWalkMode()
{
	DefaultPawnClass = AAtlasWalker::StaticClass();
}

AAtlasWalker::AAtlasWalker()
{
	PrimaryActorTick.bCanEverTick = true;
	UCameraComponent* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
	Camera->SetupAttachment(GetRootComponent());
	Camera->SetRelativeLocation(FVector(0, 0, 64));
	Camera->bUsePawnControlRotation = true;
	bUseControllerRotationYaw = true;
}

void AAtlasWalker::Tick(float Seconds)
{
	Super::Tick(Seconds);
	APlayerController* PC = Cast<APlayerController>(Controller);
	if (!PC || !PC->IsLocalController())
	{
		return;
	}
	const auto Down = [PC](const FKey& Key) { return PC->IsInputKeyDown(Key); };
	const int32 Forward = (Down(EKeys::W) || Down(EKeys::Z) || Down(EKeys::Up)) - (Down(EKeys::S) || Down(EKeys::Down));
	const int32 Side = (Down(EKeys::D) || Down(EKeys::Right)) - (Down(EKeys::A) || Down(EKeys::Q) || Down(EKeys::Left));
	AddMovementInput(GetActorForwardVector(), Forward);
	AddMovementInput(GetActorRightVector(), Side);
	float X, Y;
	PC->GetInputMouseDelta(X, Y);
	AddControllerYawInput(X * 0.13f);
	AddControllerPitchInput(-Y * 0.13f);
	if (PC->WasInputKeyJustPressed(EKeys::SpaceBar))
	{
		Jump();
	}
	if (PC->WasInputKeyJustReleased(EKeys::SpaceBar))
	{
		StopJumping();
	}
}
