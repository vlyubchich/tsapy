import re

# Read the file
with open(r'c:\Users\Slava\Documents\tsapy\l12_forecast.qmd', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the indentation issues - remove extra spaces before these lines
content = re.sub(r'        e_sarimax_h\.append', '    e_sarimax_h.append', content)
content = re.sub(r'        c_sarimax_h\.append', '    c_sarimax_h.append', content)
content = re.sub(r'        w_sarimax_h\.append', '    w_sarimax_h.append', content)

# Write back
with open(r'c:\Users\Slava\Documents\tsapy\l12_forecast.qmd', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed indentation issues")
