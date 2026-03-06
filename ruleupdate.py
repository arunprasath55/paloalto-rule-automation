import requests
import xml.etree.ElementTree as ET

FW_IP = "192.168.122.189"
API_KEY = "LUFRPT16alpBcmVuUzN2d044NzMxUXFWY0dYOFEydmc9SStxek53L01uT1J6Qk5DQzRCdzVrd2lNNVpWKzBMVXdIR0hrVEdUWFRTb1B5NVdsWG9kcnJnRERGc2VUOWJQUQ=="

OLD_OBJECTS = ["Server-1", "Server-2"]

ADDRESS_GROUP = "Jarvis_Group"

base_url = f"https://{FW_IP}/api"

requests.packages.urllib3.disable_warnings()


def get_rules():
    params = {
        "type": "config",
        "action": "get",
        "xpath": "/config/devices/entry/vsys/entry/rulebase/security/rules",
        "key": API_KEY
    }

    r = requests.get(base_url, params=params, verify=False)
    return r.text


def find_rules(xml_data):

    root = ET.fromstring(xml_data)

    matched_rules = []

    for rule in root.iter("entry"):

        rule_name = rule.attrib.get("name")

        source = rule.find("source")

        if source is not None:
            for member in source.iter("member"):
                if member.text in OLD_OBJECTS:
                    matched_rules.append(rule_name)
                    break

    return matched_rules


def replace_with_group(rule):

    xpath = f"/config/devices/entry/vsys/entry/rulebase/security/rules/entry[@name='{rule}']/source"

    element = f"""
    <source>
        <member>{ADDRESS_GROUP}</member>
    </source>
    """

    params = {
        "type": "config",
        "action": "edit",
        "xpath": xpath,
        "element": element,
        "key": API_KEY
    }

    requests.post(base_url, params=params, verify=False)

    print(f"Updated rule: {rule}")


xml_data = get_rules()

rules = find_rules(xml_data)

print("\nRules containing old servers:\n")

for r in rules:
    print(r)

print(f"\nTotal rules found: {len(rules)}")

confirm = input("\nReplace with address group? (yes/no): ")

if confirm.lower() == "yes":

    for rule in rules:
        replace_with_group(rule)

    print("\nAll rules updated.")

else:
    print("No changes made.")
