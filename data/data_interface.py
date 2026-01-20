from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Column():
    nodeType: str
    property: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

if __name__ == "__main__":
    col = Column(nodeType="Person", property="name")
    print(col.to_dict())
    print(asdict(col))

