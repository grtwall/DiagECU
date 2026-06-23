__all__ = ['Routine']

class Routine:
    DeployLoopRoutineID: int
    EraseMemory: int
    CheckProgrammingDependencies: int
    EraseMirrorMemoryDTCs: int
    @classmethod
    def name_from_id(cls, routine_id: int) -> str | None: ...
