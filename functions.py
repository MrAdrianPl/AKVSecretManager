from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.core.exceptions import ResourceNotFoundError

class KVConnection:

    def __init__(self):
        pass

    def connect(self,url,stack):
        try:
            credential = DefaultAzureCredential(exclude_interactive_browser_credential=False)
            self.client = SecretClient(vault_url=url, credential=credential)
            stack.setCurrentIndex(1)
        except ResourceNotFoundError:
            print("Resource Not Found")
        except ValueError:
            print("Incorrect URL")

    def disconnect(self,stack):
        try:
            self.client.close()
            stack.setCurrentIndex(0)

        except AssertionError:
            print("Not Logged In")            
