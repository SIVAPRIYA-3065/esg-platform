import csv
T = """total Scope 1 emissions|direct greenhouse gas output
total Scope 2 emissions|emissions from bought energy
total Scope 3 emissions|value chain emissions
Scope 1 and 2 intensity per rupee of turnover|direct and energy emissions per rupee earned
Scope 1 and 2 intensity per physical output|carbon per unit of product
renewable electricity consumption|green power used
renewable fuel consumption|non-fossil fuel energy used
total renewable energy consumed|all energy from renewable sources
non-renewable electricity consumption|conventional power used
non-renewable fuel consumption|fossil fuel energy used
total non-renewable energy consumed|all energy from non-renewable sources
total energy consumed|overall energy use
energy intensity per rupee of turnover|energy used per rupee earned
surface water withdrawal|water taken from rivers and lakes
groundwater withdrawal|water pumped from underground
third party water withdrawal|water bought from outside suppliers
seawater or desalinated water withdrawal|water sourced from the sea
total water withdrawal|all water taken in
total water consumption|water used up
water intensity per rupee of turnover|water used per rupee earned
total water discharged|water released after use
NOx emissions|nitrogen oxide releases
SOx emissions|sulphur oxide releases
particulate matter emissions|dust released to air
plastic waste generated|discarded plastic quantity
e-waste generated|discarded electronics quantity
bio-medical waste generated|medical refuse quantity
construction and demolition waste|building rubble quantity
battery waste generated|discarded battery quantity
other hazardous waste|remaining dangerous waste
total waste generated|overall refuse produced
waste recycled|refuse sent for recycling
waste re-used|refuse put back into use
waste incinerated|refuse burnt
waste landfilled|refuse buried in landfill
number of permanent employees|staff on permanent rolls
number of female permanent employees|women on permanent staff
number of permanent workers|permanent shop floor workforce
total employees|overall staff headcount
total workers|overall worker headcount
differently abled employees|staff with disabilities
women on the Board of Directors|female directors
women in Key Management Personnel|female senior managers
permanent employee turnover rate|staff attrition percentage
employee lost time injury frequency rate|LTIFR for staff
worker lost time injury frequency rate|LTIFR for workers
employee fatalities|staff deaths at work
worker fatalities|worker deaths at work
employee recordable work injuries|recorded staff injuries
worker recordable work injuries|recorded worker injuries
health and safety complaints filed|safety grievances raised
working conditions complaints filed|grievances on work conditions
sexual harassment complaints filed|POSH cases reported
discrimination complaints|workplace bias grievances
child labour complaints|grievances about underage work
employees trained on human rights|staff given rights training
well-being spending as a percentage of revenue|welfare cost share of income
gross wages paid to females as a percentage|share of pay going to women
shareholder complaints filed|grievances from shareholders
customer complaints filed|grievances from buyers
data breaches|information security leaks
product recalls|products withdrawn for safety
fines or penalties paid|monetary sanctions
bribery disciplinary actions|action taken for corruption
conflict of interest complaints about directors|director interest grievances
days of accounts payable|time taken to pay suppliers
purchases from trading houses percentage|share bought through traders
sales to dealers and distributors percentage|share sold through dealers
inputs sourced from MSMEs|purchases from small producers
inputs sourced from within India|domestic purchasing share
sustainably sourced inputs percentage|responsible procurement share
recycled input material percentage|share of reused raw material
R&D investment in environmental and social technology|green research spending share
trade association affiliations|industry body memberships
value chain partners assessed for environment|suppliers checked for environmental impact"""

with open("data/ground_truth/questionnaire_300.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "topic", "question"])
    n = 0
    for year in ["2025-26", "2024-25"]:
        for topic, line in enumerate(T.splitlines(), 1):
            a, b = line.split("|")
            for q in [f"What was the {a} in FY {year}?", f"For {year}, please report the {b}."]:
                n += 1
                w.writerow([n, topic, q])
print(n, "questions created")
