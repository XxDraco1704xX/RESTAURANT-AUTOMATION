from main import parse_order_text, resolve_order_items,update_state,main_flow

items_ordered = parse_order_text("54 58 59")['reply']

assert type(resolve_order_items(items_ordered)['reply']) == str

print(resolve_order_items(items_ordered)) #print a menu


assert parse_order_text("54 58 59")['state'] == 'SUCCESS'
print("Parse order text TEST PASSED")


