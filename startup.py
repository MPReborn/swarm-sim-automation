import os
import sys
import sqlite3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from pathlib import Path
from exceptions import SysArgNotFoundError

def get_firefox_profile(profile_name) -> Path:
    appdata_path = Path(os.getenv("APPDATA"))

    profiles: list[Path] = [f for f in (appdata_path / "Mozilla" / "Firefox" / "Profiles").iterdir() if f.is_dir()]
    specified_profile = None
    for p in profiles:
        if p.name.startswith(profile_name):
            specified_profile = p
            break
    if not specified_profile:
        print("profile not found!")
        sys.exit(0)
    return specified_profile

def get_swarm_sim_cookies(profile_name: str) -> list[dict]:
    conn = sqlite3.connect(get_firefox_profile(profile_name) / "cookies.sqlite")
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM moz_cookies WHERE host = "www.swarmsim.com";')
    cookies = []
    for cookie in cursor.fetchall():
        cookies.append({
            "name": cookie[2],
            "value": cookie[3],
            "domain": cookie[4]
        })
    return cookies

def get_swarm_sim_local_storage(profile_name: str)  -> dict:
    conn = sqlite3.connect(get_firefox_profile(profile_name) / "storage" / "default" / "https+++www.swarmsim.com" / "ls" / "data.sqlite")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM data;")
    storage_data = {}
    for d in cursor.fetchall():
        storage_data[d[0]] = d[5].decode()
    return storage_data

def go_to_tab(name: str):
    driver.find_element(By.XPATH, f"//a[starts-with(@href, '#/tab/{name}') and @class = 'ng-binding']").click()

def go_to_unit_name(tab_name: str, unit_name: str):
    go_to_tab(tab_name)
    driver.find_element(By.XPATH, f"//table[contains(concat(' ',normalize-space(@class),' '),' unit-table ')]//a[@href = '#/tab/{tab_name}/unit/{unit_name}']").click()

def go_to_unit_pos(tab_name: str, unit_pos: int):
    go_to_tab(tab_name)
    units = driver.find_elements(By.XPATH, f"//table[contains(concat(' ',normalize-space(@class),' '),' unit-table ')]//a[starts-with(@href, '#/tab/{tab_name}/unit/')]")
    units[unit_pos].click()

def sci_num_to_num(sci_num: str) -> int:
    sci_num = sci_num.strip().split("e")
    if len(sci_num) == 1:
        return(int(sci_num[0]))
    else:
        significand = float(sci_num[0]) #watch out for imprecision here, could result in incorrect ints when multiplied by large number
        exponent = int(sci_num[1])
        return int(significand * (10 ** exponent))

def singularize_lower(s: str) -> str:
    s = s.strip().lower()
    exceptions = {
        "larvae": "larva",
        "roaches": "roach",
        "hive empresses": "hive empress"
    }
    if s in exceptions:
        return exceptions[s]
    if s[-1] == "s":
        return s[:-1]
    return s

class Upgrade:
    def __init__(self, upgrade_element: WebElement) -> None:
        self.upgrade_element = upgrade_element
        self.name = upgrade_element.find_element(By.TAG_NAME, "h5").get_attribute("innerText").lower()
        self.name = " ".join(self.name.split()[:-1]) # remove the last word
        self.target_unit = None
        unit_upgrade_prefixes = ["empower", "faster", "twin"]
        if self.name.split()[0] in unit_upgrade_prefixes:
            self.target_unit = singularize_lower(self.name.split(maxsplit=1)[1])
        self.costs = self.get_costs()
    
    def get_costs(self) -> dict:
        standard_costs = ["larva", "meat", "territory"]
        costs = {
            "larva": 0,
            "meat": 0,
            "territory": 0,
            "unit_self": 0,
            "unit_higher": 0
        }
        cost_elements = self.upgrade_element.find_elements(By.XPATH, ".//cost//*[starts-with(@class, 'ng-binding ng-scope')]")
        for cost in cost_elements:
            cost_split = cost.text.split(maxsplit=1)
            cost_num, cost_name = cost_split
            cost_num = sci_num_to_num(cost_num)
            cost_name = singularize_lower(cost_name)
            if cost_name in standard_costs:
                costs[cost_name] = cost_num
            elif cost_name == self.target_unit:
                costs["unit_self"] = cost_num
            else:
                costs["unit_higher"] = cost_num
        return costs
    def __str__(self) -> str:
        return f"name: {self.name}\nunit type: {self.target_unit}\nupgrade cost: {self.costs}"

def buy_one(shop_element: WebElement):
    buttons = shop_element.find_elements(By.XPATH, ".//buyupgrade//a[starts-with(@ng-click, 'buyResource')]")
    if len(buttons) == 0:
        buttons = shop_element.find_elements(By.XPATH, ".//buyupgrade//a[starts-with(@ng-click, 'buyResource')]")
    

try:
    profile_name = sys.argv[1]
except IndexError:
    raise SysArgNotFoundError(1)
swarm_sim_cookies = get_swarm_sim_cookies(profile_name)
swarm_sim_local_storage = get_swarm_sim_local_storage(profile_name)

driver = webdriver.Firefox()
driver.implicitly_wait(2)

driver.get("https://www.swarmsim.com")

for cookie in swarm_sim_cookies:
    driver.add_cookie(cookie)

for key, value in swarm_sim_local_storage.items():
    driver.execute_script(f"window.localStorage.setItem('{key}', '{value}');")

driver.refresh()

go_to_unit_name("larva", "larva")

faster_empress = Upgrade(driver.find_element(By.XPATH, "//li[@ng-repeat = 'upgrade in visibleUpgrades']"))

print(str(faster_empress))