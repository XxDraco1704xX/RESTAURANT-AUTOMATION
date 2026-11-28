
from app import *

test_day = '2026-11-08'
greet_mock_input = 'Hola, carta por favor', 
{'names': None,'whatsapp': '+573209876543'},

assert greet('Hola, carta por favor', 
          {'names':'Andrea Gómez',
          'whatsapp': '+573209876543'},
          2) == 'ok'

print(f'TEST PASSED: client greeted')

def test_con_cliente_sin_nombre(greet_mock_input):
    result = greet(greet_mock_input)
    assert result == 'SUCCESS (no crashes)'

assert return_price(restaurant ={
    'id': 1,
    'day': '2026-11-08', #Domingo
}) == 'SUCCESS'

print("Return price, test passed")

assert return_menu()['status'] == 'SUCCES'

assert return_menu({'id': 1, 'day': '2026-11-08'}) == 'SUCCESS' 

#If date not exists: 
assert return_menu({'id': 1, 'day': '2026-12-10'}) == 'SUCCESS (no crashes)'

assert get_or_create_client({'name': 'Andrea Gomez', 'whatsapp': '+573209876543'}) == 'SUCCESS'

assert ask_order({})