import re
import pandas as pd

# 读取文件
with open('print.txt', 'r') as f:
    content = f.read().strip()

if not content:
    raise ValueError("❌ 文件为空")

# 提取所有 token：保留逗号分隔的字段，但把花括号内容当作整体
tokens = []
current = ""
in_brace = False
for char in content:
    if char == '{':
        in_brace = True
        current += char
    elif char == '}':
        in_brace = False
        current += char
        tokens.append(current)
        current = ""
    elif char == ',' and not in_brace:
        if current:
            tokens.append(current)
            current = ""
    else:
        current += char
if current:
    tokens.append(current)

# 清理空白
tokens = [t.strip() for t in tokens if t.strip()]

# 按记录分组
records = []
i = 0
while i < len(tokens):
    # 第一个字段必须是实例名（含下划线或特定前缀）
    name = tokens[i]
    if not re.match(r'^(VDD|VSS|RTC|SPI|GPIO|CLK|USB|MIPI|TOP|BOTTOM|LEFT|RIGHT|IO)', name):
        i += 1
        continue

    # 判断接下来是 4 字段还是 5 字段
    # 如果 tokens[i+2] 是 "fixed" 或 "undefined"，则是 5 字段
    if i + 4 < len(tokens) and tokens[i + 2] in ('fixed', 'undefined'):
        # 5字段: name, cell, attr, start, bbox
        record = {
            'Instance_Name': name,
            'Cell_Type': tokens[i + 1],
            'Attr': tokens[i + 2],
            'Start_Coord': tokens[i + 3],
            'BBox': tokens[i + 4]
        }
        i += 5
    elif i + 3 < len(tokens):
        # 4字段: name, cell, start, bbox
        record = {
            'Instance_Name': name,
            'Cell_Type': tokens[i + 1],
            'Attr': '',  # 空
            'Start_Coord': tokens[i + 2],
            'BBox': tokens[i + 3]
        }
        i += 4
    else:
        break

    # 解析坐标
    def extract_nums(s):
        return [float(x) for x in re.findall(r'[-+]?\d*\.\d+|\d+', s)]

    start_vals = extract_nums(record['Start_Coord'])
    bbox_vals = extract_nums(record['BBox'])

    if len(start_vals) >= 2 and len(bbox_vals) >= 4:
        records.append({
            'Instance_Name': record['Instance_Name'],
            'Cell_Type': record['Cell_Type'],
            'Attr': record['Attr'],
            'Start_X': start_vals[0],
            'Start_Y': start_vals[1],
            'BBox_X1': bbox_vals[0],
            'BBox_Y1': bbox_vals[1],
            'BBox_X2': bbox_vals[2],
            'BBox_Y2': bbox_vals[3]
        })

# 转为 DataFrame
df = pd.DataFrame(records)

# 输出
output_file = 'full_power_io_layout.xlsx'
df.to_excel(output_file, index=False)
print(f"✅ 成功提取 {len(df)} 条记录（之前可能只提取了 ～60 条，现在应为 90+）")
print(f"📁 已保存到: {output_file}")