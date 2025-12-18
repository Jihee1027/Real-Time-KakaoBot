from abc import ABC, abstractmethod

class ITask(ABC):
    @abstractmethod
    def load_config(self):
        pass
    
    @abstractmethod
    def execute_sequence(self):
        pass