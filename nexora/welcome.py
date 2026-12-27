"""Per-group welcome messages for new-member events."""
class GroupWelcomeManager:
    def __init__(self):
        self.messages = {}
        self.goodbyes = {}

    def set(self, group_id: int, text: str) -> None:
        text = text.strip()
        if not text or len(text) > 500:
            raise ValueError("متن خوش‌آمدگویی باید بین ۱ تا ۵۰۰ نویسه باشد.")
        self.messages[int(group_id)] = text

    def disable(self, group_id: int) -> bool:
        return self.messages.pop(int(group_id), None) is not None

    def get(self, group_id: int) -> str | None:
        return self.messages.get(int(group_id))


    def set_goodbye(self, group_id: int, text: str) -> None:
        text = text.strip()
        if not text or len(text) > 500:
            raise ValueError("متن خداحافظی باید بین ۱ تا ۵۰۰ نویسه باشد.")
        self.goodbyes[int(group_id)] = text

    def disable_goodbye(self, group_id: int) -> bool:
        return self.goodbyes.pop(int(group_id), None) is not None

    def get_goodbye(self, group_id: int) -> str | None:
        return self.goodbyes.get(int(group_id))
