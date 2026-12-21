from flask import Response
from twilio.twiml.messaging_response import MessagingResponse


def formatear_menu(items: list):
    categories = {
        "ENTRADA": ("ENTRADAS", []),
        "PROTEÍNA": ("PROTEÍNAS", []),
        "ACOMPAÑAMIENTO": ("ACOMPAÑAMIENTO", []),
        "BEBIDA": ("BEBIDAS", []),
        "SOPAS": ("SOPAS", [])
    }

    for item in items:
        name,category = item[0],item[1]
        if category in categories:
            categories[category][1].append('name')
    
    sections = [
        f"{title}:\n" + "\n".join(f"- {name}" for name in values)
        for title, values in categories.values()
        if values
    ]
    #return "\n\n".join(sections)


def recibir_test():
    flow_result = main_flow("HOLA, cArta, por favor", {
        "id": 1,
        "day": "2026-11-08",
    })

    if isinstance(flow_result, dict) and "menu_items" in flow_result:
        text = formatear_menu(flow_result["menu_items"])
    elif isinstance(flow_result, dict):
        text = flow_result.get("twilio_response", "")
    else:
        text = str(flow_result)

    resp = MessagingResponse()
    resp.message(text)
    xml_body = str(resp)
    print(xml_body)
    return Response(xml_body, mimetype="application/xml")
