from src.task.interface import ITask

from src.task.nnd_b1_task import NndB1Task
from src.task.nnd_b2_task import NndB2Task
from src.task.rollpress_task import RollpressTask
from src.task.bobbin_task import BobbinTask
from src.task.coater_b1_task import CoaterB1Task
from src.task.coater_b2_task import CoaterB2Task
from src.task.unloader_task import UnloaderTask
from src.task.qa_task import QATask


class Sequence:
    def __init__(self, tasks: list[ITask] = None):
        # Setup sequence components here
        self.tasks = tasks if tasks is not None else []
    
    def init_tasks(self):
        # Define task initialization logic here
        # Clear any existing tasks first to avoid duplicates
        self.tasks.clear()
        
        # self.tasks.append(NndB1Task())
        self.tasks.append(NndB2Task())
        self.tasks.append(RollpressTask())
        self.tasks.append(BobbinTask())
        # self.tasks.append(CoaterB1Task())
        # self.tasks.append(CoaterB2Task())
        self.tasks.append(UnloaderTask())
        self.tasks.append(QATask())
    
    def get_tasks(self) -> list[ITask]:
        return self.tasks