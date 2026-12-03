from app import *

test_day = '2026-11-08'

greet_mock_input = 'Hola, carta por favor',
client_mock_corrupted = {'names': None,'whatsapp': '+573209876543'}
restaurant = {
    'id': 1,
    'day': '2026-11-08', #Domingo
}
assert greet('hola, CARTA por favor', 
          {'names':'Andrea Gómez',
          'whatsapp': '+573209876543'},
          restaurant)['status'] == "SUCCESS"

print(f'TEST PASSED: client greeted')

def test_con_cliente_sin_nombre(greet_mock_input):
    result = greet(greet_mock_input, client_mock_corrupted, {'id':1, 'day': '2026-11-08'})
    assert result == 'SUCCESS (no crashes)'

assert return_price(restaurant, 'Mesa por favor')['status'] == 'SUCCESS'
print("Return price (for eat at restaurant request), TEST PASSED")


assert return_price(restaurant, 'para llevar por favor')['status'] == 'SUCCESS'
print("Return price, for take away, TEST PASSED")

assert return_menu({'id': 1, 'day': '2026-11-08'})['status'] == 'SUCCESS' 
print('Menu returned')

#assert confirm((54,56,57)) == 'SUCCESS'
#print('Order confirmation succeed')

#If date not exists: 
assert return_menu({'id': 1, 'day': '2026-12-10'})['status'] == 'NO MENU'
print("Edge case, no menu in day selected responded well")

#Get or create client tests
assert get_or_create_client({'names': 'Andrea Gomez', 'whatsapp': '+573209876543'}) == "Client already exists"

print('TEST PASSED: Cliente already existing ')

#Client not existing test

assert get_or_create_client({'names':'Camilo Gomez', 'whatsapp': '+57330540201'}) == "Client didn't exists, already created"
print('TEST PASSED: Client not existing inserted')

