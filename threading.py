##Only Reference For Now


import time

from PyQt6.QtCore import pyqtSlot, pyqtSignal, QThread,QSize,Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout,QHBoxLayout, QTextEdit,QStackedWidget,QPushButton,QSizePolicy

class FalcondBackgroundStateChecking(QThread):
    """
    rather simplistic way to monitor falcond history and status
    """
    resultAvailable = pyqtSignal(object)
    
    def __init__(self):
        QThread.__init__(self)


        # mark the thread is alive
        self.alive = True

    def run(self):
        
        print("Thread :: start")

        for i in range(1, 30):
            time.sleep(1)

            if not self.alive:
                break

        if not self.alive:
            print("Thread :: Computation cancelled")
            return            
        
    
        print("Thread :: end")

        
        result = {

        }

        # emit result to the AppWidget
        self.resultAvailable.emit(result)        

    def stop(self):
        # mark this thread as not alive
        self.alive = False
        # wait for it to really finish
        #self.wait()    

class FalcondInfoWidget(QWidget):
    def __init__(self):
        super().__init__()
        BUTTONSIZE = QSize(50,30)
    
    @pyqtSlot()
    def StartRunning(self):
        self.running_thread = FalcondBackgroundStateChecking()
        self.running_thread.resultAvailable.connect(self.GetResults)
        self.running_thread.start()
        print('Async load of falcond data')
    
    
    @pyqtSlot(object)
    def GetResults(self, result):
        
        print('falcond data was loaded')
        
        self.ReloadDisplayedText(result)
        

        self.running_thread.start()

    @pyqtSlot()
    def ResumeRunning(self):
        print('falcond data loading was restored')
        self.running_thread = FalcondBackgroundStateChecking()
        self.running_thread.start()

    @pyqtSlot()
    def StopRunning(self):
        print('falcond data loading was interupted')
        self.running_thread.stop()
        self.running_thread = None
