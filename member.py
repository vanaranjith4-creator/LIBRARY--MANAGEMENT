# member.py - Member class

class Member:
    def __init__(self, member_id, name, phone):
        self.member_id = member_id
        self.name = name
        self.phone = phone

    def to_line(self):
        return f"{self.member_id}|{self.name}|{self.phone}"

    def __str__(self):
        return f"{self.member_id} | {self.name} | {self.phone}"
