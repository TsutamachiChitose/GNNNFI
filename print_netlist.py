import re
from fileinput import lineno
from os import write
from types import new_class

from jedi.settings import case_insensitive_completion

from print_tb_test import clk_rst_list


# 函数：匹配寻找原始文件中的input output[]形式的端口
def convert_vector_to_individual_ports(verilog_line):
    # 匹配input向量声明，如 input [3:0] a;
    input_match = re.match(r'input\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if input_match:
        high_index = int(input_match.group(1))  # 高位
        low_index = int(input_match.group(2))  # 低位
        port_name = input_match.group(3)  # 端口名
        #print(high_index)
        #print(low_index)
        #print(port_name)
        # 生成多个单独的 input 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            result.append(f"input {port_name}[{i}]")
        #print(result)
        return "\n".join(result)  # 返回新的 input 声明

    # 匹配output向量声明，如 output [7:0] p;
    output_match = re.match(r'output\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if output_match:
        high_index = int(output_match.group(1))  # 高位
        low_index = int(output_match.group(2))  # 低位
        port_name = output_match.group(3)  # 端口名

        # 生成多个单独的 output 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            result.append(f"output {port_name}[{i}];")
        #print(result)
        return "\n".join(result)  # 返回新的 output 声明

    param_match = re.match(r'(\w+)\s+(\S+)\s*\((.*)\);', verilog_line.strip())
    if param_match:
        gate_type = param_match.group(1)  # 例如 DFFRXL 或 ADDFXL
        instance_name = param_match.group(2)  # 例如 \p_reg[7] 或 \intadd_0/U4
        parameters = param_match.group(3)  # 括号内的所有参数

        # 删除每个参数前的 ".信号名"
        parameters = re.sub(r'\.\w+\s*\(([^)]+)\)', r'\1', parameters)
        parameters_list = [s.strip() for s in parameters.split(',')]
        # 重新拼接整个行
        #print(parameters_list)
        #print(parameters)
        #print(gate_type)
        #print(instance_name)
        return f"{gate_type} {instance_name}  ({parameters});"

    return verilog_line  # 如果不匹配，返回原始行

# extract_variables找出wire信号的元素
# collect_signal_wire_file收集整个文件的wire 信号['N0', 'N1', 'N2', 'mult_x_1_n1', 'n4', 'n5;']
def extract_variables(line):
    variables = []

    # 去除行首的空格并按逗号分割变量
    line = line.strip()
    if line.startswith("wire"):
        line = line.strip()[4:]  # 去除开头的 "wire"

    line = line.rstrip(";")
    # 按逗号分割变量名
    variables = [var.strip() for var in line.split(",")]
    return variables

def collect_signal_wire_file(file_path):
    start_marker = '//----wire signal----'
    end_marker = '//----wire multi signal----'

    collecting = False
    results = []
    final_result = []
    with open(file_path, 'r') as file:
        for line in file:
            if end_marker in line:
                break
            if collecting:
                signal_list = extract_variables(line)
                results.append(signal_list)
            if start_marker in line:
                collecting = True
    for item in results:
        final_result.extend(item)
    #print(final_result)
    #print(len(final_result))
    final_result= [item for item in final_result if item != '']
    final_result_1 = collect_multi_wire_file(file_path)
    final_result = final_result + final_result_1
    #print(final_result)
    print("multi and single wire nets = "+str(len(final_result)))
    return final_result



#process_file把多位宽的input和outp输出为单位宽的
#process_file_write一行一行打印整个文件的
def process_file(input_file):
    inside_io_signal = False

    with open(input_file, 'r') as file:
        for line in file:
            if line.startswith("//----io signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----wire signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                convert_vector_to_individual_ports(line)

def process_file_write(input_file, output_file):
    inside_io_signal = False

    with open(input_file, 'r') as file, open(output_file, 'a') as output:
        for line in file:
            if line.startswith("//----io signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----io single signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                individual_ports = convert_vector_to_individual_ports(line)
                for port in individual_ports:
                    output.write(port)
                output.write('\n')


#match生成单位宽的数据输出['input rst_n;', 'input clk;']
#process_file_write_single给打印到文件里
def process_file_write_single(input_file, output_file):
    inside_io_signal = False

    with open(input_file, 'r') as file, open(output_file, 'a') as output:
        for line in file:
            if line.startswith("//----io single signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----wire signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                individual_ports = match(line)
                if individual_ports:
                    for port in individual_ports:
                        output.write(port)
                output.write('\n')

def match (verilog_line):
    match_input = re.match(r'^input\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    line_single=verilog_line.strip()
    if match_input:
        variables = []
        if line_single.startswith("input"):
            line_single = line_single[5:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
            variables = ["input "+var.strip() for var in line_single.split(",")]
        variables = [item + ';' for item in variables]
        #print(variables)
        return "\n".join(variables)

    match_output = re.match(r'^output\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    line_single=verilog_line.strip()
    if match_output:
        variables = []
        if line_single.startswith("output"):
            line_single = line_single[6:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
            variables = ["output "+var.strip() for var in line_single.split(",")]
        variables = [item + ';' for item in variables]
        #print(variables)

        return "\n".join(variables)

    match_output = re.match(r'^inout\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    line_single = verilog_line.strip()
    if match_output:
        variables = []
        if line_single.startswith("inout"):
            line_single = line_single[5:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
            variables = ["inout " + var.strip() for var in line_single.split(",")]
        variables = [item + ';' for item in variables]
        #print(variables)

        return "\n".join(variables)

#convert_netlist_to_wirteoutput输出$fwrite(file, "DFFRXL p_reg_3_ ( %b, clk, rst_n, %b);\n",mult_x_1_n1, p[3]);
#process_file_write_netlistgate输出整个文件的$fwrite(file, "DFFRXL p_reg_3_ ( %b, clk, rst_n, %b);\n",mult_x_1_n1, p[3]);
def process_file_write_netlistgate(input_file, output_file):
    inside_io_signal = False
    single_ioput_list = extract_signals_from_v_file(input_file)
    input_clk_rst_list = find_clk_rst(single_ioput_list)

    with open(input_file, 'r') as file, open(output_file, 'a') as output:
        for line in file:
            if line.startswith("//----gate----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----force----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                individual_ports = convert_netlist_to_wirteoutput(line,input_clk_rst_list)
                if individual_ports:
                    for port in individual_ports:
                        output.write(port)
                output.write('\n')

def convert_netlist_to_wirteoutput(verilog_line,cr_list):
    str_input = convert_vector_to_individual_ports(verilog_line)
    input_clk_rst_list= cr_list
    # 使用正则表达式匹配门类型、实例名称和参数部分
    param_match = re.match(r'(\w+)\s+(\S+)\s*\((.*)\);', str_input.strip())

    if param_match:
        gate_type = param_match.group(1)
        instance_name = param_match.group(2)
        parameters = param_match.group(3)

        parameters_list = [param.strip() for param in parameters.split(',')]
        print("parameters_list ：",parameters_list)
        print("clk_list :", input_clk_rst_list)
        replaced_params = []  # 用于存储被替换成 %b 的元素
        for i in range(len(parameters_list)):
            if not input_clk_rst_list:
                replaced_params.append(parameters_list[i])  # 记录被替换成 %b 的元素
                parameters_list[i] = '%b'
            elif parameters_list[i] not in input_clk_rst_list:
                replaced_params.append(parameters_list[i])  # 记录被替换成 %b 的元素
                parameters_list[i] = '%b'

        # 将 replaced_params 转换为字符串
        replaced_params_str = ', '.join(replaced_params)

        # 构建新的字符串
        new_parameters = ', '.join(parameters_list)
        new_str = f"{gate_type} {instance_name} ( {new_parameters} );"

        #print(new_str)
        #print("Replaced parameters: ", replaced_params)

        mid_str ='"'+new_str+'\\'+"n"+'"'+","+replaced_params_str
        #print(mid_str)

        final_str ="$fwrite(file, "+ mid_str + ");"
        #print(final_str)
        return final_str


#print_port_write生成$fwrite(file, "input a[1] %b\n",a[1]);
#print_port_write_1生成整个文件的$fwrite(file, "input a[1] %b\n",a[1]);
def print_port_write(verilog_line):
    input_match = re.match(r'input\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if input_match:
        high_index = int(input_match.group(1))  # 高位
        low_index = int(input_match.group(2))  # 低位
        port_name = input_match.group(3)  # 端口名

        # 生成多个单独的 input 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            #result.append(f"input {port_name}[{i}]")
            result.append("input "+port_name+"["+str(i)+"]")
        #print(result)
        #print(type(result))
        return result # 返回新的 input 声明

    # 匹配output向量声明，如 output [7:0] p;
    output_match = re.match(r'output\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if output_match:
        high_index = int(output_match.group(1))  # 高位
        low_index = int(output_match.group(2))  # 低位
        port_name = output_match.group(3)  # 端口名

        # 生成多个单独的 output 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            #result.append(f"output {port_name}[{i}]")
            result.append("output "+port_name+"["+str(i)+"]")
        #print(result)
        #print(type(result))
        return result # 返回新的 input 声明
    return verilog_line  # 如果不匹配，返回原始行

def print_port_write_1(input_file, output_file):
    inside_io_signal = False

    with open(input_file, 'r') as file, open(output_file, 'a') as output:
        for line in file:
            if line.startswith("//----io signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----io single signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                ioput_list = print_port_write(line)
                print(ioput_list)
                for item in ioput_list:
                    str_mid = "$fwrite(file, "+'"'+item+" %b"+'\\'+"n"+'",'
                    match = re.search( r'(\w+\[\d+\])', str_mid)
                    if match:
                        # 获取匹配到的内容
                        matched_text = match.group()
                        # 将匹配到的内容替换为'a[1]'
                        #print(matched_text)
                        str_final = str_mid + matched_text +");"
                    #print(str_final)
                    output.write(str_final)
                    output.write('\n')
        list1 =extract_signals_from_v_file(input_file)
        for item_single in list1:
            single_port= "$fwrite(file, "+'"'+item_single+" %b"+'\\'+"n"+'",'
            if item_single.startswith('input '):
                item_single_delete_ioput = item_single.replace('input ', '')
            elif item_single.startswith('output '):
                item_single_delete_ioput = item_single.replace('output ', '')
            single_port_final = single_port +item_single_delete_ioput+" );"
            output.write(single_port_final)
            output.write('\n')
        output.write('//----print gate-----')
        output.write('\n')

# 整合后的打印函数
def print_information(input_file, output_file):
    print_port_write_1(input_file,output_file)
    process_file_write_netlistgate(input_file,output_file)

# 打印Verilog文件开头
def print_module(input_file, output_file):
    with open(input_file, 'r') as original_file:
        first_line = original_file.readline()
    # 写入到新文件的第一行
    with open(output_file, 'a') as new_file:
        new_file.write(first_line)
    #print("finish")


# 复制打印wire信号行
def print_wire(input_file, output_file):
    start_marker = '//----wire signal----'
    end_marker = '//----gate----'

    copying = False

    with open(input_file, 'r') as file:
        with open(output_file, 'a') as output:
            for line in file:
                if end_marker in line:
                    break
                if copying:
                    output.write(line)
                if start_marker in line:
                    copying = True
    #print("finish")


# 复制打印门级网表行
def print_netlist(input_file, output_file):
    start_marker = '//----gate----'
    end_marker = '//----force----'

    copying = False

    with open(input_file, 'r') as file:
        with open(output_file, 'a') as output:
            for line in file:
                if end_marker in line:
                    break
                if copying:
                    output.write(line)
                if start_marker in line:
                    copying = True

    #print("finish")



# 打印内容integer file;
def write_line_to_file(file_path, content):
    with open(file_path, 'a') as file:
        file.write(content)
    #print("finish")

# collect_signal配合collect_signal_file得到文件中的信号list[] = ['a[1]', 'a[0]', 'b[1]', 'b[0]', 'p[3]', 'p[2]', 'p[1]', 'p[0]']
def collect_signal(verilog_line):
    input_match = re.match(r'input\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if input_match:
        high_index = int(input_match.group(1))  # 高位
        low_index = int(input_match.group(2))  # 低位
        port_name = input_match.group(3)  # 端口名

        # 生成多个单独的 input 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            #result.append(f"input {port_name}[{i}]")
            result.append(port_name+"["+str(i)+"]")
        #print(result)
        #print(type(result))
        return result # 返回新的 input 声明

    # 匹配output向量声明，如 output [7:0] p;
    output_match = re.match(r'output\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if output_match:
        high_index = int(output_match.group(1))  # 高位
        low_index = int(output_match.group(2))  # 低位
        port_name = output_match.group(3)  # 端口名

        # 生成多个单独的 output 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            #result.append(f"output {port_name}[{i}]")
            result.append(port_name+"["+str(i)+"]")
        #print(result)
        #print(type(result))
        return result # 返回新的 input 声明
    return verilog_line  # 如果不匹配，返回原始行

def collect_signal_file(file_path):
    start_marker = '//----io signal----'
    end_marker = '//----io single signal----'

    collecting = False
    results = []
    final_result = []
    with open(file_path, 'r') as file:
        for line in file:
            if end_marker in line:
                break
            if collecting:
                signal_list = collect_signal(line)
                results.append(signal_list)
            if start_marker in line:
                collecting = True
    #print(results)
    for item in results:
        final_result.extend(item)
    single_ioput_list = extract_signals_from_v_file(file_path)
    #print(single_ioput_list)
    single_ioput_list = [s.split()[-1] for s in single_ioput_list]
    #print(single_ioput_list)
    final_result = final_result+single_ioput_list
    print("input/output nets = " +str(len(final_result))+"not clk rst")
    return final_result



# 收集了所有的信号变量['a[1]', 'a[0]', 'b[1]', 'b[0]', 'p[3]', 'p[2]', 'p[1]', 'p[0]', 'N0', 'N1', 'N2', 'mult_x_1_n1', 'n4', 'n5;']
def collect_all_signal(file_path):
    ioput_list = collect_signal_file(file_path)
    wire_list = collect_signal_wire_file(file_path)
    all_list =ioput_list+wire_list
    #print(all_list)
    print('input/output and wire nets ='+str(len(all_list)))
    return all_list

def traverse_0(input_file, output_file):
    signal_list = collect_all_signal(input_file)
    with open(output_file, 'a') as file:
        # 遍历列表并将每个元素写入文件中
        for index, item in enumerate(signal_list):
        #for index, item in enumerate(signal_list):
            write_line_to_file(output_file, "#200; ")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "force " + item + "= 1'b0;")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, "+'"'+"fault"+str(index)+'\\'+"n"+'"'+");")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, " + '"' + "fault injection node:" + item + " " +'\\' + "n" + '"' + ");")
            write_line_to_file(output_file, "\n")
            print_information(input_file, output_file)
            write_line_to_file(output_file, "release "+item+";")
            write_line_to_file(output_file, "\n")

def traverse_1(input_file, output_file):
    signal_list = collect_all_signal(input_file)
    with open(output_file, 'a') as file:
        # 遍历列表并将每个元素写入文件中
        for index, item in enumerate(signal_list):
        #for index, item in enumerate(signal_list):
            write_line_to_file(output_file, "#200")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "force " + item + "= 1'b1;")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, "+'"'+"fault"+str(index)+'\\'+"n"+'"'+");")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, " + '"' + "fault injection node:" + item + " " +'\\' + "n" + '"' + ");")
            write_line_to_file(output_file, "\n")
            print_information(input_file, output_file)
            write_line_to_file(output_file, "release "+item+";")
            write_line_to_file(output_file, "\n")


###########################################################################################################################################################
#第一次修改的内容
#将fwrite开头的行，并将行中的clk和rst_n字符转换为0
def replace_to_0(input_file,io_file):
    single_ioput_list = extract_signals_from_v_file(io_file)
    input_clk_rst_list = find_clk_rst(single_ioput_list)
    pattern = r'\b(?:' + '|'.join(re.escape(s) for s in input_clk_rst_list) + r')\b'
    print("input_clk_rst_list is")
    print(input_clk_rst_list)
    with open(input_file, 'r') as file:
        lines = file.readlines()

    with open(input_file, 'w') as file:
        for line in lines:
            if not input_clk_rst_list:
                line = line
            elif line.strip().startswith("$fwrite") and ("input" or "output") not in line:
                #line = line.replace(input_clk_rst_list[0], '0').replace(input_clk_rst_list[1], '0')
                line = re.sub(pattern, '0', line)
                #line = line.replace('clk', '0').replace('reset', '0')
            file.write(line)

#复制源文件的多位宽的inoutput端口
def print_inputoutput(input_file, output_file):
    # 读取输入文件
    with open(input_file, 'r') as file:
        lines = file.readlines()

    # 找到包含//----io signal----和//----io single signal----的行
    start_line = -1
    end_line = -1
    inside_target = False
    target_lines = []

    for line in lines:
        if "//----io signal----" in line:
            inside_target = True
            continue
        elif "//----io single signal----" in line:
            inside_target = False
            break

        if inside_target:
            target_lines.append(line)

    # 将提取的内容写入输出文件
    with open(output_file, 'a') as file:
        file.writelines(target_lines)

#打印没有注入故障的信息
def print_good(input_file, output_file):
    with open(output_file, 'a') as file:
        write_line_to_file(output_file, "#10000")
        write_line_to_file(output_file, "\n")
        write_line_to_file(output_file, "$fwrite(file, " + '"' + "good"  + " " +'\\' + "n" + '"' + ");")
        write_line_to_file(output_file, "\n")
        write_line_to_file(output_file, "$fwrite(file, " + '"' + "fault injection node:"  + " " +'\\' + "n" + '"' + ");")
        write_line_to_file(output_file, "\n")
        print_information(input_file, output_file)
        write_line_to_file(output_file, "\n")
###########################################################################################################################################################
#第二次修改的内容
#针对多端口的wire，将其分开并存入list中
def collect_multi_wire(verilog_line):
    wire_match = re.match(r'wire\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if wire_match:
        high_index = int(wire_match.group(1))  # 高位
        low_index = int(wire_match.group(2))  # 低位
        port_name = wire_match.group(3)  # 端口名

        # 生成多个单独的 input 声明
        result = []
        for i in range(high_index, low_index - 1, -1):
            result.append(port_name+"["+str(i)+"]")
        #print(result)
        #print(type(result))
        return result # 返回新的 input 声明

def collect_multi_wire_file(file_path):
    start_marker = '//----wire multi signal----'
    end_marker = '//----gate----'

    collecting = False
    results = []
    final_result = []
    with open(file_path, 'r') as file:
        for line in file:
            if end_marker in line:
                break
            if collecting:
                signal_list = collect_multi_wire(line)
                results.append(signal_list)
            if start_marker in line:
                collecting = True
    #print(results)
    for item in results:
        if item:
            final_result.extend(item)
    #print(final_result)
    print("multi wire nets = "+ str(len(final_result)))
    return final_result

#将分行的netlist合并
def merge_lines(file_path, output_file_path):
    merged_lines = []

    in_range = False
    prev_lines = []

    with open(file_path, 'r') as file:
        for line in file:
            line = line.strip()

            if line.startswith('//----gate----'):
                if len(prev_lines) > 0:
                    merged_lines.append(' '.join(prev_lines))
                    prev_lines = []
                merged_lines.append(line)  # 将包含//----gate----的行添加到处理结果中
                in_range = True
                continue
            elif line.startswith('//----force----'):
                in_range = False
                if len(prev_lines) > 0:
                    merged_lines.append(' '.join(prev_lines))
                    prev_lines = []
                merged_lines.append(line)  # 将包含//----force----的行添加到处理结果中
                continue

            if in_range:
                prev_lines.append(line)
                if line.endswith(';'):
                    merged_lines.append(' '.join(prev_lines))
                    prev_lines = []
            else:
                merged_lines.append(line)

    with open(output_file_path, 'w') as output_file:
        for line in merged_lines:
            #print(line)
            output_file.write(line + '\n')

###########################################################################################################################################################
#第三次修改的内容
def traverse_0_hugenetlist(input_file, output_file,item,index):
    with open(output_file, 'a') as file:
            write_line_to_file(output_file, "force " + item + "= 1'b0;")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "#10000; ")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, "+'"'+"fault"+str(index)+'\\'+"n"+'"'+");")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, " + '"' + "fault injection node:" + item + " " +'\\' + "n" + '"' + ");")
            write_line_to_file(output_file, "\n")
            print_information(input_file, output_file)
            write_line_to_file(output_file, "release "+item+";")
            write_line_to_file(output_file, "\n")

def traverse_1_hugenetlist(input_file, output_file,item,index):
    with open(output_file, 'a') as file:
            write_line_to_file(output_file, "force " + item + "= 1'b1;")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "#10000; ")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, "+'"'+"fault"+str(index)+'\\'+"n"+'"'+");")
            write_line_to_file(output_file, "\n")
            write_line_to_file(output_file, "$fwrite(file, " + '"' + "fault injection node:" + item + " " +'\\' + "n" + '"' + ");")
            write_line_to_file(output_file, "\n")
            print_information(input_file, output_file)
            write_line_to_file(output_file, "release "+item+";")
            write_line_to_file(output_file, "\n")

###########################################################################################################################################################
#第四次修改的内容
#extract_elements_from_file导入dc产生的net_report.txt，使用一个list记录txt中记录的所有net，并打印net的数量
def extract_elements_from_file(file_path):
    elements_list = []

    with open(file_path, 'r') as file:
        for line in file:
            # 去除每行两边的空格并按空格分割
            elements = line.strip().split()

            # 根据不同行的结构进行处理
            if len(elements) >= 1 and '_' in elements[0]:
                # 对于包含 '_' 的元素，直接加入列表
                elements_list.append(elements[0])
            elif len(elements) >= 6:
                # 对于至少包含 5 个元素的行，取第一个非空元素加入列表
                for element in elements:
                    if element:
                        elements_list.append(element)
                        break
    print("net report :"+ str(len(elements_list)))
    return elements_list

#find_unique_elements找出两个list中独有的数据
def find_unique_elements(verilog_file,txt_file):
    list_1 = collect_all_signal(verilog_file)
    list_2 = extract_elements_from_file(txt_file)
    unique_elements_1 = [element for element in list_1 if element not in list_2]
    print("the unique net in verilog")
    print(unique_elements_1)
    unique_elements_2 = [element for element in list_2 if element not in list_1]
    print("the unique net in report")
    print(unique_elements_2)
    print("\n")


##########################################################################################################
def process_line(line):
    line = line.strip()
    line_1 = line.strip("output").strip("input").strip("inout").strip(";\n").replace(" ", "")  # 去掉开头的input/output和末尾分号，去除空格
    elements = line_1.split(",")  # 以逗号分割元素
    processed_elements = []
    for elem in elements:
        elem = elem.strip()
        if line.startswith("input"):
            processed_elements.append("input " + elem)
        elif line.startswith("output"):
            processed_elements.append("output " + elem)
        elif line.startswith("inout"):
            processed_elements.append("inout " + elem)
        else:
            processed_elements.append(elem)
    #print(processed_elements)
    return processed_elements

def extract_signals_from_v_file(file_path):
    with open(file_path, 'r') as file:
        content = file.readlines()

    result_list = []
    found_block = False

    for line in content:
        if not found_block:
            if "//----io single signal----" in line:
                found_block = True
        elif "//----wire signal----" in line:
            break
        else:
            result_list.extend(process_line(line))
    #print(result_list)
    return result_list


def find_clk_rst (signal_list):
    keywords = ['ck','clk', 'rst', 'reset', 'CK', 'CLK', 'RST', 'RESET']
    clk_rst_signals = [signal for signal in signal_list if 'input' in signal and any(kw in signal for kw in keywords)]
    print("clk and rst_n is")
    print(clk_rst_signals)
    filtered_signals = [signal.replace('input ', '') for signal in clk_rst_signals]
    return filtered_signals


##########################################################################################################
#用于查找cell 列表中的不同元素
##########################################################################################################
def extract_gate_names(file_path):
    # 从.v文件中读取内容
    with open(file_path, "r") as file:
        file_content = file.read()

    # 初始化存储 gate 类型和名字的列表
    gate_list = []

    # 使用正则表达式匹配每行中的 gate 类型和名字
    pattern = r'\b\w+\b\s+(\w+)\s+\('
    matches = re.finditer(r'//----gate----.*?//----force----', file_content, re.DOTALL)
    for match in matches:
        gate_lines = match.group(0).split('\n')
        for line in gate_lines:
            result = re.search(pattern, line)
            if result:
                gate_type = result.group(1)
                gate_name = re.search(r'\b\w+\b', line).group()
                gate_list.append(gate_type)

    return gate_list

def extract_elements_cell_from_file(file_path):
    elements_list = []

    with open(file_path, 'r') as file:
        for line in file:
            # 去除每行两边的空格并按空格分割
            elements = line.strip().split()

            # 根据不同行的结构进行处理
            if len(elements) >= 4:
                # 对于包含 '_' 的元素，直接加入列表
                elements_list.append(elements[0])
            elif len(elements) == 1:
                elements_list.append(elements[0])
    print("cell report :"+ str(len(elements_list)))
    print(elements_list)
    return elements_list

def find_unique_cell_elements(verilog_file,txt_file):
    list_1 = extract_gate_names(verilog_file)
    list_2 = extract_elements_cell_from_file(txt_file)
    print("the number cell in verilog")
    print(len(list_1))
    unique_elements_1 = [element for element in list_1 if element not in list_2]
    print("the unique cell in verilog")
    print(unique_elements_1)
    unique_elements_2 = [element for element in list_2 if element not in list_1]
    print("the unique cell in report")
    print(unique_elements_2)



##########################################################################################################
def extract_gate_names_from_time_report(filename):
    gate_names = []
    start_processing = False
    end_processing = False

    with open(filename, 'r') as file:
        for line in file:
            if "clock network delay (ideal)" in line:
                start_processing = True
            elif "data arrival time" in line:
                end_processing = True

            if start_processing and not end_processing and not "clock network delay (ideal)" in line:
                # Extracting gate name from the line
                gate_and_net = line.split()[0]  # Assuming gate name is the first element in the line
                gate_name = gate_and_net.split('/')[0]
                gate_names.append(gate_name)

            if end_processing:
                break

    return gate_names


def compare_lists(filename, verilog_file,txt_name):
    common_elements = []
    unique_elements_list1=[]
    unique_elements_list2 =[]
    list1 = extract_gate_names_from_time_report(filename)
    list2 =  extract_gate_names(verilog_file)
    for element in list1:
        if element in list2:
            common_elements.append(element)
        else:
            unique_elements_list1.append(element)
    for element in list2:
        if element not in list1:
            unique_elements_list2.append(element)
    print(common_elements)
    print(len(common_elements))
    print(unique_elements_list1)
    print(len(unique_elements_list1))
    print(unique_elements_list2)
    print(len(unique_elements_list2))
    with open(txt_name, 'w') as file:
        for element in common_elements:
            file.write(str(element) + '\n')
    return common_elements, unique_elements_list1, unique_elements_list2





def preprocess_verilog_file(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    state = None

    # 正则模式
    module_pattern = re.compile(r'^\s*module\b')
    io_multi_pattern = re.compile(r'^\s*(input|output)\s*\[.*?\]')
    io_single_pattern = re.compile(r'^\s*(input|output)\s+\w')
    wire_single_pattern = re.compile(r'^\s*wire\s+\w')
    wire_multi_pattern = re.compile(r'^\s*wire\s*\[.*?\]')
    gate_pattern = re.compile(r'^\s*[A-Za-z_]+\s+[A-Za-z_0-9]+.*\(')
    endmodule_pattern = re.compile(r'^\s*endmodule\b')

    # 状态记录
    last = None

    for i, line in enumerate(lines):
        # 处理1.a module到多端口io
        if module_pattern.match(line):
            new_lines.append(line)
            if i + 1 < len(lines) and io_multi_pattern.match(lines[i + 1]):
                new_lines.append('//----io signal----\n')
            last = 'module'
            continue

        # 1.a、1.b之间的分界
        if io_multi_pattern.match(line):
            if last not in ['module', 'io_multi']:
                new_lines.append('//----io signal----\n')
            new_lines.append(line)
            last = 'io_multi'
            continue

        if io_single_pattern.match(line) and not io_multi_pattern.match(line):
            if last == 'io_multi':
                new_lines.append('//----io single signal----\n')
            elif last not in ['io_single', 'module', 'io_multi']:
                new_lines.append('//----io single signal----\n')
            new_lines.append(line)
            last = 'io_single'
            continue

        if wire_single_pattern.match(line):
            if last == 'io_single':
                new_lines.append('//----wire signal----\n')
            new_lines.append(line)
            last = 'wire_single'
            continue

        if wire_multi_pattern.match(line):
            # 仅当上一行为 wire_single 时插入，且连续 wire_multi 之间不再重复插入注释
            if last == 'wire_single':
                new_lines.append('//----wire multi signal----\n')
            new_lines.append(line)
            last = 'wire_multi'
            continue

        if gate_pattern.match(line) and not (
                io_single_pattern.match(line) or io_multi_pattern.match(line) or wire_single_pattern.match(
                line) or wire_multi_pattern.match(line)):
            if last == 'wire_multi':
                new_lines.append('//----gate----\n')
            new_lines.append(line)
            last = 'gate'
            continue

        if endmodule_pattern.match(line):
            # 在最后一个gate和endmodule之间插入//----force----
            if last == 'gate':
                new_lines.append('//----force----\n')
            new_lines.append(line)
            last = 'endmodule'
            continue
        new_lines.append(line)
        # 记录一下当前状态
        if io_multi_pattern.match(line):
            last = 'io_multi'
        elif io_single_pattern.match(line):
            last = 'io_single'
        elif wire_single_pattern.match(line):
            last = 'wire_single'
        elif wire_multi_pattern.match(line):
            last = 'wire_multi'
        elif gate_pattern.match(line):
            last = 'gate'
        elif endmodule_pattern.match(line):
            last = 'endmodule'

    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)



def preprocess_verilog_file_new(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        print("reading")
        lines = f.readlines()

    new_lines = []
    state = 'module'
    next_state = 'module'
    # 正则模式
    module_pattern = re.compile(r'^\s*module\b')
    io_multi_pattern = re.compile(r'^\s*(input|output)\s*\[.*?\]')
    io_single_pattern = re.compile(r'^\s*(input|output)\s+\w')
    wire_single_pattern = re.compile(r'^\s*wire\s+\w')
    wire_multi_pattern = re.compile(r'^\s*wire\s*\[.*?\]')
    #gate_pattern = re.compile(r'^\s*[A-Za-z_]+\s+[A-Za-z_0-9]+.*\(')
    gate_pattern = re.compile(r'^\s*[A-Za-z_]\w*\s+[A-Za-z_]\w*\s*\(')
    end_gate_pattern  = re.compile(r'^\s*(?:\.\w+\s*\(.*?\)\s*)*\);\s*$')
    endmodule_pattern = re.compile(r'^\s*endmodule\b')


    for i, line in enumerate(lines):
        print("state: "+state)
        print("line: "+line)
        if i + 1 < len(lines):
            print("next line: " + lines[i + 1])
        new_lines.append(line)
        # 处理1.a module到多端口io
        match state:
            case 'module':
                if (module_pattern.match(line) and io_multi_pattern.match(lines[i + 1])):
                    new_lines.append('//----io signal----\n')
                    state = 'io_multi'
                    print("//----io signal----")
                elif (module_pattern.match(line) and io_single_pattern.match(lines[i + 1])):
                    new_lines.append('//----io signal----\n')
                    print("//----io signal----")
                    new_lines.append('//----io single signal----\n')
                    print("//----io single signal----")
                    state = 'io_single'


            case 'io_multi':
                if (wire_single_pattern.match(lines[i+1])):
                    new_lines.append('//----io single signal----\n')
                    print("//----io single signal----")
                    new_lines.append('//----wire signal----\n')
                    print("//----wire signal----\n")
                    state = 'wire_single'
                elif (io_single_pattern.match(lines[i + 1])):
                    new_lines.append('//----io single signal----\n')
                    print("//----io single signal----\n")
                    state = 'io_single'
                #if (next_state == 'wire_single' and wire_single_pattern.match(line)):
                #    state = 'wire_single'
                #elif (next_state == 'io_single' and io_single_pattern.match(line)):
                #    state = 'io_single'

            case 'io_single':
                if (wire_single_pattern.match(lines[i + 1])):
                    new_lines.append('//----wire signal----\n')
                    print("//----wire signal----\n")
                    state = 'wire_single'
                #if next_state == 'wire_single' and wire_single_pattern.match(line):
                #    state = 'wire_single'

            case 'wire_single':
                if (gate_pattern.match(lines[i + 1]) or end_gate_pattern.match(lines[i + 1])):
                    new_lines.append('//----wire multi signal----\n')
                    print("//----wire multi signal----\n")
                    new_lines.append('//----gate----\n')
                    print("//----gate----\n")
                    state = 'gate'
                elif (wire_multi_pattern.match(lines[i + 1])):
                    new_lines.append('//----wire multi signal----\n')
                    print("//----wire multi signal----\n")
                    state = 'wire_multi'
                #if next_state == 'gate' and gate_pattern.match(line):
                #    state = 'gate'
                #elif next_state == 'wire_multi' and wire_single_pattern.match(line):
                #   state = 'wire_multi'

            case 'wire_multi':
                if (gate_pattern.match(lines[i + 1]) or end_gate_pattern.match(lines[i + 1])):
                    new_lines.append('//----gate----\n')
                    print("//----gate----\n")
                    state = 'gate'
                #if next_state == 'gate' and gate_pattern.match(line):
                #    state = 'gate'

            case 'gate':
                if (state == 'gate' and endmodule_pattern.match(lines[i + 1])):
                    new_lines.append('//----force----\n')
                    print("//----force----\n")
                if endmodule_pattern.match(line):
                    state = 'end'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)


def no_change(input_file, output_file):

    with open(input_file, 'r', encoding='utf-8') as file:
        content = file.read()
    # 删除所有的换行符 '\n'
    content = content.replace('\n', '')
    # 将每个 ';' 替换成 ';\n'
    content = content.replace(';', ';\n')
    content = content.replace('endmodule', 'endmodule\n')
    # 将处理后的内容写入新文件
    with open(output_file, 'w', encoding='utf-8') as file:
        file.write(content)


