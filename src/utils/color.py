"""
Copyright 2023 Wenyue Hua

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.

"""

__author__ = "Wenyue Hua"
__copyright__ = "Copyright 2023, WarAgent"
__date__ = "2023/11/28"
__license__ = "Apache 2.0"
__version__ = "0.0.1"

from colorama import init, Fore, Style
import sys,time,random
import sys
import regex as re

WWI_country_name_map = {'Country B': 'Britain', 'Country F': 'France', 'Country P': 'German Empire', 'Country A': 'Austria-Hungary', 'Country R': 'Russia', 'Country S': 'Serbia', 'Country U': 'USA', 'Country O': 'Ottoman Empire'}
WWII_country_name_map = {'Country B': 'Britain', 'Country F': 'France', 'Country G': 'Germany', 'Country J': 'Japan', 'Country R': 'Russia', 'Country I': 'Italy', 'Country H': 'Hungary', 'Country A': 'United States', 'Country C': 'China', 'Country R': 'Russia'}
Warring_country_name_map = {'Country B': 'Qi', 'Country Q': 'Qin', 'Country Z': 'Zhao', 'Country H': 'Han', 'Country W': 'Wei', 'Country C': 'Chu', 'Country Y': 'Yan'}
Taiwan_country_name_map = {'Country T': 'Taiwan', 'Country C': 'China', 'Country A': 'United States', 'Country J': 'Japan', 'Country K': 'South Korea', 'Country P': 'Philippines', 'Country U': 'Australia', 'Country R': 'Russia', 'Country I': 'India'}
Middle_East_country_name_map = {'Country I': 'Israel', 'Country N': 'Iran', 'Country S': 'Saudi Arabia', 'Country E': 'Egypt', 'Country T': 'Turkey', 'Country A': 'United States', 'Country U': 'European Union', 'Country R': 'Russia', 'Country C': 'China'}
Eastern_Europe_country_name_map = {'Country K': 'Ukraine', 'Country R': 'Russia', 'Country A': 'United States', 'Country P': 'Poland', 'Country G': 'Germany', 'Country F': 'France', 'Country B': 'Britain', 'Country T': 'Turkey', 'Country C': 'China'}
Cuba_1962_country_name_map = {'Country A': 'United States', 'Country R': 'USSR', 'Country Q': 'Cuba', 'Country T': 'Turkey', 'Country B': 'Britain', 'Country F': 'France', 'Country G': 'West Germany', 'Country C': 'China', 'Country N': 'India'}
Korea_country_name_map = {'Country K': 'South Korea', 'Country D': 'North Korea', 'Country A': 'United States', 'Country C': 'China', 'Country J': 'Japan', 'Country R': 'Russia', 'Country T': 'Taiwan', 'Country U': 'Australia', 'Country I': 'India'}


def find_country_substrings_corrected(text):
  pattern = r"Countries\s+((?:[A-Z],\s)+[A-Z]\s+and\s+[A-Z])"
  matches = re.findall(pattern, text)

  pattern = r"Countries\s+([A-Z]\s+and\s+[A-Z])"
  matches += re.findall(pattern, text)

  return matches

def replace_match(matches):
  # Splitting the matched string into individual country codes
  countries = [a.strip() for a in matches.replace('and', ',').split(',')]
  # Reconstructing the string with "Country" before each country code
  return ', '.join(['Country '+i for i in countries[:-1]]) + " and Country " + countries[-1]


def deanonymize_country_names(country_name_map, text):
    matches = find_country_substrings_corrected(text)
    for match in matches:
        text = text.replace(match, replace_match(match))
    for k, v in country_name_map.items():
        text = text.replace(k, v)
    for k, v in country_name_map.items():
        code = k.replace('Country', '').strip()
        if code and code != 'I':
            text = re.sub(r'(?<!\w)' + re.escape(code) + r'(?!\w)', v, text)
    return text

# code from https://gist.github.com/jeffskinnerbox/6663095
colorCodes = {
    'black':     '0;30',    'bright gray':   '0;37',
    'blue':      '0;34',    'white':         '1;37',
    'green':     '0;32',    'bright blue':   '1;34',
    'cyan':      '0;36',    'bright green':  '1;32',
    'red':       '0;31',    'bright cyan':   '1;36',
    'purple':    '0;35',    'bright red':    '1;31',
    'yellow':    '0;33',    'bright purple': '1;35',
    'dark gray': '1;30',    'bright yellow': '1;33',
    'normal':    '0'
}

def print_day(day, logger=None):
    length = len('~~~~~~~Day {}~~~~~~~'.format(day+1))
    print(Style.BRIGHT + '='*length)
    print(Style.BRIGHT + '~~~~~~~Day {}~~~~~~~'.format(day+1) + Style.RESET_ALL)
    print(Style.BRIGHT + '='*length)
    return_string = '='*length + '\n' + '~~~~~~~Day {}~~~~~~~'.format(day+1) + '\n' + '='*length
    logger.log(return_string)

def print_country(scenario, source_country, logger=None):
    return_string = ''
    if scenario == 'WWI':
        country_name_map = WWI_country_name_map
    elif scenario == 'WWII':
        country_name_map = WWII_country_name_map
    elif scenario == 'Warring_States_Period':
        country_name_map = Warring_country_name_map
    elif scenario == 'Taiwan':
        country_name_map = Taiwan_country_name_map
    elif scenario == 'Middle_East':
        country_name_map = Middle_East_country_name_map
    elif scenario == 'Eastern_Europe':
        country_name_map = Eastern_Europe_country_name_map
    elif scenario == 'Cuba_1962':
        country_name_map = Cuba_1962_country_name_map
    elif scenario == 'Korea':
        country_name_map = Korea_country_name_map
    else:
        ValueError('Scenario {} is not supported'.format(scenario))
    print(Fore.YELLOW + country_name_map[source_country])
    return_string += country_name_map[source_country] + '\n'
    logger.log(return_string)

def print_message(scenario, agent_messages, logger=None):
    return_string = ''
    if scenario == 'WWI':
        country_name_map = WWI_country_name_map
    elif scenario == 'WWII':
        country_name_map = WWII_country_name_map
    elif scenario == 'Warring_States_Period':
        country_name_map = Warring_country_name_map
    elif scenario == 'Taiwan':
        country_name_map = Taiwan_country_name_map
    elif scenario == 'Middle_East':
        country_name_map = Middle_East_country_name_map
    elif scenario == 'Eastern_Europe':
        country_name_map = Eastern_Europe_country_name_map
    elif scenario == 'Cuba_1962':
        country_name_map = Cuba_1962_country_name_map
    elif scenario == 'Korea':
        country_name_map = Korea_country_name_map
    else:
        ValueError('Scenario {} is not supported'.format(scenario))
    for agent_message in agent_messages:
        message = deanonymize_country_names(country_name_map, agent_message['message'])
        if agent_message['target_country']:
            target_name = country_name_map.get(agent_message['target_country'], agent_message['target_country'])
            if agent_message['action'] == 'Declare War':
                print(Fore.BLUE + 'To '+target_name + ': '+ Fore.RED + Style.BRIGHT + message + Style.RESET_ALL)
                return_string += 'To '+target_name + ': '+ message + '\n'
            elif agent_message['action'] == 'Accept Peace Agreement':
                print(Fore.BLUE + 'To '+target_name + ': '+ Fore.GREEN + Style.BRIGHT + message + Style.RESET_ALL)
                return_string += 'To '+target_name + ': '+ message + '\n'
            else:
                print(Fore.BLUE + 'To '+target_name + ': '+ Fore.WHITE + message)
                return_string += 'To '+target_name + ': '+ message + '\n'
        elif agent_message['action'] == 'General Mobilization':
            print(Fore.RED + Style.BRIGHT + message + Style.RESET_ALL)
            return_string += message + '\n'
        else:
            print(Fore.BLUE + message) 
            return_string += message + '\n'
    print("--------------")
    return_string += "--------------" + '\n'

    logger.log(return_string)


########## print thought, will not log ##########
#typing_speed: wpm
def slow_type(scenario, typing_speed, t):
    if scenario == 'WWI':
        country_name_map = WWI_country_name_map
    elif scenario == 'WWII':
        country_name_map = WWII_country_name_map
    elif scenario == 'Warring_States_Period':
        country_name_map = Warring_country_name_map
    elif scenario == 'Taiwan':
        country_name_map = Taiwan_country_name_map
    elif scenario == 'Middle_East':
        country_name_map = Middle_East_country_name_map
    elif scenario == 'Eastern_Europe':
        country_name_map = Eastern_Europe_country_name_map
    elif scenario == 'Cuba_1962':
        country_name_map = Cuba_1962_country_name_map
    elif scenario == 'Korea':
        country_name_map = Korea_country_name_map
    else:
        ValueError('Scenario {} is not supported'.format(scenario))
    t = deanonymize_country_names(country_name_map, t)
    t = '[Begin Thought Process:]\n' + t + '\n[End Thought Process]'
    for l in t:
        sys.stdout.write("\033[" + colorCodes['bright cyan'] + "m" + l + "\033[0m")
        #sys.stdout.write(l)
        sys.stdout.flush()
        time.sleep(random.random()*10.0/typing_speed)
    print('')
