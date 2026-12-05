from abc import ABC, abstractmethod


class Serializable(ABC):
    @abstractmethod
    def ke_baris(self) -> dict:
        pass
