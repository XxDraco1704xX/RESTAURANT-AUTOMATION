


class SQLqueries: 
    def __init__(self,query,state):
        self.query = query 
        self.state = state 



object1 = queries('INSERT INTO conversations (phone,state)', "RETURNING_MENU")
print(object1.query)

