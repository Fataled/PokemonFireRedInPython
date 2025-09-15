class pokemon:
    def __init__(self,name, type: list[str], HP, Attack, SpAttack, Defense, SpDefense, Speed, Total):
        self.name = name
        self.type = type
        self.HP = HP
        self.Attack = Attack
        self.SpAttack = SpAttack
        self.Defense = Defense
        self.SpDefense = SpDefense
        self.Speed = Speed
        self.Total = HP + Attack + Defense + SpDefense + Speed + Speed

