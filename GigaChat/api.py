from langchain_core.messages import HumanMessage, SystemMessage
from langchain_gigachat.chat_models import GigaChat
from settings.config import get_key


class GigaChatAPI:

    giga = GigaChat(credentials=f"{get_key('GIGA_CHAT_KEY')}", model='GigaChat', verify_ssl_certs=False,)

    _messages = [
        SystemMessage("Ты телеграм - бот школьный дневник, который развлекает пользователя.")
    ]

    def send_message(self, text):
        self._messages.append(HumanMessage(content=text))
        res = self.giga.invoke(self._messages)
        self._messages.append(res)
        return res.text()



