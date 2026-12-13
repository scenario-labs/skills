#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AtlasWalker.generated.h"

UCLASS()
class AAtlasWalker : public ACharacter
{
	GENERATED_BODY()

public:
	AAtlasWalker();
	virtual void Tick(float Seconds) override;
};
