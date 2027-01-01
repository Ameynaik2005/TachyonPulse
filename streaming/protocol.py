from pydantic import BaseModel, ConfigDict, Field
from pydantic import model_validator


class ProfilingSnapshot(BaseModel):

    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    seq: int = Field(ge=1)

    window_s: float = Field(
        gt=0,
        allow_inf_nan=False
    )

    samples: int = Field(ge=0)

    stacks: str

    @model_validator(mode="after")
    def validate_sample_count(self):

        total = 0

        for line in self.stacks.splitlines():

            if not line.strip():
                continue

            stack, count = line.rsplit(maxsplit=1)

            count = int(count)

            if count <= 0:
                raise ValueError(
                    "Stack count must be positive"
                )

            total += count

        if total != self.samples:
            raise ValueError(
                "Sample count does not match folded stacks"
            )

        return self