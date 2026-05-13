from datetime import datetime
from pydantic import BaseModel, Field, ValidationError, model_validator
from enum import Enum


class Rank(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode='after')
    def check_space_mission(self) -> 'SpaceMission':
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")
        has_leader = any(
            member.rank == Rank.COMMANDER or member.rank == Rank.CAPTAIN
            for member in self.crew
            )
        if not has_leader:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
                )
        if self.duration_days > 365:
            experienced = [m for m in self.crew if m.years_experience >= 5]
            if len(experienced) / len(self.crew) < 0.5:
                raise ValueError(
                    "Long missions require at least 50% experienced crew"
                    )
        all_active = all(member.is_active for member in self.crew)
        if not all_active:
            raise ValueError("All crew members must be active")
        return self


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 40)

    sarah = CrewMember(
        member_id="C001",
        name="Sarah Connor",
        rank=Rank.COMMANDER,
        age=45,
        specialization="Mission Command",
        years_experience=15,
    )
    john = CrewMember(
        member_id="C002",
        name="John Smith",
        rank=Rank.LIEUTENANT,
        age=37,
        specialization="Navigation",
        years_experience=8,
    )
    alice = CrewMember(
        member_id="C003",
        name="Alice Johnson",
        rank=Rank.OFFICER,
        age=28,
        specialization="Engineering",
        years_experience=3,
    )

    valid_mission = SpaceMission(
        mission_id="M2024_MARS",
        mission_name="Mars Colony Establishment",
        destination="Mars",
        launch_date=datetime(2024, 12, 1, 10, 0, 0),
        duration_days=900,
        crew=[sarah, john, alice],
        budget_millions=2500.0,
    )

    print("Valid mission created:")
    print(f"Mission: {valid_mission.mission_name}")
    print(f"ID: {valid_mission.mission_id}")
    print(f"Destination: {valid_mission.destination}")
    print(f"Duration: {valid_mission.duration_days} days")
    print(f"Budget: ${valid_mission.budget_millions}M")
    print(f"Crew size: {len(valid_mission.crew)}")
    print("Crew members:")
    for member in valid_mission.crew:
        print(f"- {member.name} ({member.rank.value})"
              f" - {member.specialization}"
              )

    print("=" * 40)

    melissa = CrewMember(
        member_id="C101",
        name="Melissa Smith",
        rank=Rank.CADET,
        age=45,
        specialization="Mission Command",
        years_experience=15,
    )
    johnny = CrewMember(
        member_id="C102",
        name="Johnny Jones",
        rank=Rank.LIEUTENANT,
        age=37,
        specialization="Navigation",
        years_experience=8,
    )
    louis = CrewMember(
        member_id="C103",
        name="Louis Quatorze",
        rank=Rank.OFFICER,
        age=28,
        specialization="Engineering",
        years_experience=3,
    )

    print("Expected validation error:")
    try:
        SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2024, 12, 1, 10, 0, 0),
            duration_days=900,
            crew=[melissa, johnny, louis],
            budget_millions=2500.0,
        )
    except ValidationError as e:
        print(e.errors()[0]["msg"])


if __name__ == "__main__":
    main()
