from PyQt6.QtCore import QSize,Qt
from PyQt6.QtWidgets import (QPushButton
                             ,QSizePolicy
                             #,QComboBox
                             ,QLabel
                             ,QHBoxLayout
                             #,QCheckBox
                             ,QLineEdit
                             ,QVBoxLayout
                             #,QFrame
                             ,QStackedWidget
                             ,QWidget
                             #,QRadioButton
                             #,QListWidget
                             #,QDialog
                             ,QScrollArea
                             ,QCompleter
                             )
#from PyQt6.QtGui import QColor
from functions import KVConnection


class LogIntoKeyVault(QWidget):
    def __init__(self):
        super().__init__()

        self.MainLayout = QVBoxLayout()
        self.UrlInput = StandardInputTemplate("Key Vault URL:",QSize(300,24),"")
        self.UrlInput.Input_Field.setStyleSheet('font-size: 22px')
        
        self.LoginButton = StandardButtonTemplate("Connect To \nAzure Key Vault")
        self.LoginButton.setFixedSize(QSize(280,60))

        self.connection = KVConnection()

        self.LogOutButton = StandardButtonTemplate("Disconnect")
        self.LogOutButton.setFixedSize(QSize(280,60))
        
        self.stacked = QStackedWidget()
        self.stacked.addWidget(self.LoginButton)
        self.stacked.addWidget(self.LogOutButton)

        
        self.LoginButton.clicked.connect(lambda url=self.UrlInput.Input_Field.text(): self.connection.connect(url,self.stacked))
        
        self.SecretsList = SecretsListWidget()
        
        self.LoginButton.clicked.connect(self.SecretsList.Load_Connector)

        self.LoginButton.clicked.connect(self.SecretsList.Load_Secrets)
        
        self.LogOutButton.clicked.connect(lambda: self.connection.disconnect(self.stacked))


        self.TopLayout = QHBoxLayout()
        self.TopLayout.addLayout(self.UrlInput)
        self.TopLayout.addWidget(self.stacked,alignment=Qt.AlignmentFlag.AlignTop)
        
        self.TopLayout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.MainLayout.addLayout(self.TopLayout)
        
        self.UrlInput.Input_Field.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.setLayout(self.MainLayout)



class SecretsListWidget(QScrollArea):
    
    def __init__(self):
        super().__init__()    
        self.SecretsInstances = []
        self.WidgetInside = QWidget()
        self.MainLayout = QVBoxLayout()
        
        self.searchbar = QLineEdit()
        self.searchbar.textChanged.connect(self.update_display)        
        self.MainLayout.addWidget(self.searchbar)
    def Load_Connector(self,connection:KVConnection):
        try:
            self.connection = connection
        except AttributeError:
            print("Cant Load Connector")

    def Load_Secrets(self):
        try:
            self.secrets_properties = self.connection.client.list_properties_of_secrets()
            self.add_secrets_widgets()
        except AttributeError:
            print("Unable To Load Secrets List")

            self.completer_secret_names = QCompleter(self.secret_names)
            self.completer_secret_names.setCaseSensitivity(Qt.CaseInsensitive)
            self.searchbar.setCompleter(self.completer_secret_names)

            self.completer_secret_tag = QCompleter(self.secret_content_types)
            self.completer_secret_tag.setCaseSensitivity(Qt.CaseInsensitive)
            self.searchbar.setCompleter(self.completer_secret_names)
            
            
    def __iter__(self):
        element:SecretWidget
        for element in self.SecretsInstances:
            yield element

    def get_secret_by_name(self,name):
        for element in self:
            if element.secret_name == name:
                return element

    def load_secrets_to_list(self):
        for secret in self.secrets_properties:
            secret_widget = SecretWidget(secret.name,self.connection)
            self.SecretsInstances.append(secret_widget)

    def add_secrets_widgets(self):
        self.secret_names = []
        self.secret_content_types = []
        for secret in self.secrets_properties:
            widget = SecretWidget(secret.name,secret.SecretProperties.content_type,self.connection)
            self.secret_names.append(secret.name)
            self.secret_content_types.append(secret.SecretProperties.content_type)
            self.SecretsInstances.append(widget)
            self.MainLayout.addWidget(widget)
            self.WidgetInside.setLayout(self.MainLayout)
            self.setWidget(self.WidgetInside)
            
    def update_display(self, text):
        for widget in self.WidgetInside:
            if text.lower() in widget.name.lower():
                widget.show()
            else:
                widget.hide()            


class SecretWidget(QWidget):
    def __init__(self,secret_name,tag_name,connection):
        super().__init__()
        self.secret_name = secret_name
        self.tag_name = tag_name
        self.connection:KVConnection = connection
        self.Lable_Secret_Name = StandardLableTemplate(self.secret_name)
        self.Lable_Tag_Name = StandardLableTemplate(self.tag_name)
        self.Show_Secret_Value = StandardButtonTemplate("Show Secret Value")
        self.Hide_Secret_Value = StandardButtonTemplate("Hide Secret Value")

        self.TopPart = QHBoxLayout()
        self.LowerPart = QHBoxLayout()
        self.MainLayout = QVBoxLayout()
        
        self.TopPart.addWidget(self.Lable_Secret_Name)
        self.TopPart.addWidget(self.Lable_Tag_Name)

        self.LowerPart.addWidget(self.Show_Secret_Value)
        self.LowerPart.addWidget(self.Hide_Secret_Value)

        self.MainLayout.addLayout(self.TopPart)
        self.MainLayout.addLayout(self.LowerPart)

        self.setLayout(self.MainLayout)
    

    def show_secret_value(self):
        self.Secret_Value = self.connection.client.get_secret(self.secret_name)
        self.Secret_Value_Label = StandardLableTemplate(self.Secret_Value)
        self.MainLayout.addWidget(self.Secret_Value_Label)

    def drop_secret_value(self):
        self.MainLayout.removeWidget(self.Secret_Value_Label)
        self.Secret_Value_Label = None
        self.Secret_Value = None
        
    def show(self):
        """
        Show this widget, and all child widgets.
        """
        for w in [self, self.Lable_Secret_Name, self.Lable_Tag_Name, self.Show_Secret_Value, self.Hide_Secret_Value]:
            w.setVisible(True)

    def hide(self):
        """
        Hide this widget, and all child widgets.
        """
        for w in [self, self.Lable_Secret_Name, self.Lable_Tag_Name, self.Show_Secret_Value, self.Hide_Secret_Value]:
            w.setVisible(False)



class StandardButtonTemplate(QPushButton):

    def __init__(self,ButtonText:str,Tooltipstr=None):
        super().__init__() 
        self.setText(ButtonText)
        self.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed))
        self.setFixedSize(QSize(100,40))

        if Tooltipstr is not None:
            self.setToolTip(Tooltipstr)
            
class StandardInputTemplate(QVBoxLayout):
    def __init__(self,LableName: str,size:QSize,DefaultValues,Tooltipstr=None):
        super().__init__()
        self.def_lable = QLabel(LableName)
        
        self.Input_Field = QLineEdit()
        
        self.Input_Field.setSizePolicy(QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Preferred))
        self.Input_Field.setMinimumSize(size)
        self.Input_Field.setProperty("class","Standard_Input")
        self.Input_Field.setText(DefaultValues)
        self.Input_Field.setMaximumHeight(60)
        
        self.inside = QHBoxLayout()
        self.inside.addWidget(self.def_lable)
        self.inside.addWidget(self.Input_Field)
        self.addLayout(self.inside)


class StandardLableTemplate(QLabel):
    def __init__(self,LableName: str,size:QSize = None):
        super().__init__()
        self.setText(LableName)
        self.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum))
        if size:
            self.setMinimumSize(size)

    # def DisplayInfoIcon(self,tooltipstr):
    #     self.inside.addWidget(StandardIcon(20,20,tooltipstr))    