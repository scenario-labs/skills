#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "AtlasTerrainCommandlet.generated.h"

UCLASS()
class UAtlasTerrainCommandlet : public UCommandlet
{
	GENERATED_BODY()
public:
	UAtlasTerrainCommandlet();
	virtual int32 Main(const FString& Params) override;
};
