import random
import re

from pycparser.ply.yacc import resultlimit

'''
1.generate_unique_random_binary:
生成随机的 SignalWidth 位二进制字符串，并存储在used_values这个list中，并避免重复

2.generate_verilog_random_values
此处SignalWidth是一个list

'''

def generate_unique_random_binary(used_values,SignalWidth):
    while True:
        random_value = bin(random.randint(0, 2**(SignalWidth) - 1))[2:].zfill(SignalWidth)
        if random_value not in used_values:
            used_values.add(random_value)
            return random_value

# 将生成随机值并写入 Verilog 文件的功能包装成一个函数
def generate_verilog_random_values_new(file_name ,number_of_print,SignalNameList,SignalWidthList):
    SIGNUM = len(SignalWidthList)
    with open(file_name, "a") as file:
        for i in range(number_of_print):
            file.write("  #10\n")
            for j in range(SIGNUM):
                used_values = set()
                content = generate_unique_random_binary(used_values, int(SignalWidthList[j]))
                file.write(f"  {SignalNameList[j]} = {int(SignalWidthList[j])}'b{content};\n")
            file.write("\n")

def generate_verilog_random_values_old(file_name ,num_values ,SignalWidth):
    SIGNUM = len(SignalWidth)
    print(SIGNUM)
    with open(file_name, "a") as file:
        for i in range(num_values):
            file.write("   #10\n")
            for j in range(SIGNUM):
                used_values = set()
                content = generate_unique_random_binary(used_values, int(SignalWidth[j]))
                file.write(f"   SIG_{j+1} = {int(SignalWidth[j])}'b{content};\n")
            file.write("\n")



def generate_signal(file_name ,SignalWidth ,reg_signal_num):
    SIGNUM = len(SignalWidth)
    with open(file_name, "a") as file:
        for i in range(SIGNUM):
            if(i<reg_signal_num):
                file.write(f"   reg [{int(SignalWidth[i]-1)}:0] SIG_{i+1};\n")
            else:
                file.write(f"   wire [{int(SignalWidth[i]-1)}:0] SIG_{i+1};\n")
        file.write("\n")


def generate_module(file_name ,SignalWidth):
    SIGNUM = len(SignalWidth)
    with open(file_name, "a") as file:
        file.write("data_rtl u_data_rtl(")
        file.write("\n")
        for i in range(SIGNUM):
            if(i == SIGNUM-1):
                file.write(f"   .SIG_{i+1}(SIG_{i+1})\n")
            else:
                file.write(f"   .SIG_{i+1}(SIG_{i+1}),\n")
        file.write(");")
        file.write("\n")


def generate_verilog_random_values_time(file_name ,num_values ,SignalWidth, clk_num):
    SIGNUM = len(SignalWidth)-2-(clk_num-1)
    print(SIGNUM)
    with open(file_name, "a") as file:
        for i in range(num_values):
            file.write("   #10\n")
            for j in range(SIGNUM):
                used_values = set()
                content = generate_unique_random_binary(used_values, int(SignalWidth[j+2+(clk_num-1)]))
                file.write(f"   SIG_{j+3+(clk_num-1)} = {int(SignalWidth[j+2+(clk_num-1)])}'b{content};\n")
            file.write("\n")


'''
以下部分的函数是为调用dw库的函数的方法设计的，即外包法
1.tb_input_output_extract:
争对多位宽的signal信号，此函数读取verilog line提取其中的high_index和对应的signal_type以及port_name

2.tb_process_file：
提取//----io signal----到//----io single signal----之间的input_list和output_list
包括type ,high index , port name


3.tb_single_input_output
争对单位宽的signal信号，读取verilog line，提取其中的port 那么以及对应的signal_type

4.tb_process_file_write_single
提取//----io single signal----到//----wire signal----之间的input_list_without_clk_rst,input_port_name_list,output_port_name_list ,inout_port_name_list
'''

def tb_input_output_extract(verilog_line):
    # 匹配input向量声明，如 input [3:0] a;
    input_match = re.match(r'input\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if input_match:
        high_index = int(input_match.group(1))  # 高位
        low_index = int(input_match.group(2))  # 低位
        port_name = input_match.group(3)  # 端口名
        #print(high_index)
        signal_type = 1
        return port_name,(high_index+1),signal_type # 返回新的 input 声明

    # 匹配output向量声明，如 output [7:0] p;
    output_match = re.match(r'output\s*\[(\d+):(\d+)\]\s*(\w+);', verilog_line.strip())
    if output_match:
        high_index = int(output_match.group(1))  # 高位
        low_index = int(output_match.group(2))  # 低位
        port_name = output_match.group(3)  # 端口名
        #print(high_index)
        signal_type = 0
        return port_name,(high_index+1),signal_type  # 返回新的 output 声明



def tb_process_file(input_file):
    inside_io_signal = False
    input_index_list = []
    output_index_list = []
    input_port_list = []
    output_port_list = []
    with open(input_file, 'r') as file:
        for line in file:
            if line.startswith("//----io signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----io single signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                port_name,high_index,signal_type = tb_input_output_extract(line)
                if signal_type == 1:
                    input_index_list.append(high_index)
                    input_port_list.append(port_name)
                elif signal_type == 0:
                    output_index_list.append(high_index)
                    output_port_list.append(port_name)
    #print(f"input index list is {input_index_list} and input port list is {input_port_list}")
    #print(f"output index list is {output_index_list} and output port list is {output_port_list}")
    return input_index_list,input_port_list,output_index_list,output_port_list



def tb_single_input_output (verilog_line):
    input_port_name_list = []
    output_port_name_list = []
    inout_port_name_list = []
    line_single = verilog_line.strip()
    match_input = re.match(r'^input\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    if match_input:
        if line_single.startswith("input"):
            line_single = line_single[5:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
        for var in line_single.split(","):
            input_port_name_list.append(var)
        signal_type = 1
        return input_port_name_list,signal_type

    match_output = re.match(r'^output\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    if match_output:
        if line_single.startswith("output"):
            line_single = line_single[6:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
        for var in line_single.split(","):
            output_port_name_list.append(var)
        signal_type = 2
        return output_port_name_list,signal_type

    match_inout = re.match(r'^inout\s+(\w+)(,\s*\w+)*;$', verilog_line.strip())
    if match_inout:
        if line_single.startswith("inout"):
            line_single = line_single[5:]  # 去除开头的 "input"
        if line_single.endswith(';'):
            line_single = line_single[:-1]
        for var in line_single.split(","):
            inout_port_name_list.append(var)
        signal_type = 3
        return inout_port_name_list,signal_type




def tb_process_file_write_single(input_file,input_clk_rst_list):
    inside_io_signal = False
    input_port_name_list = []
    output_port_name_list = []
    inout_port_name_list = []
    with open(input_file, 'r') as file:
        for line in file:
            if line.startswith("//----io single signal----"):
                inside_io_signal = True
                continue
            elif line.startswith("//----wire signal----"):
                inside_io_signal = False
                break
            if inside_io_signal and line:
                port_list,signal_type = tb_single_input_output(line)
                if signal_type == 1:
                    input_port_name_list = input_port_name_list + port_list
                elif signal_type == 2:
                    output_port_name_list = output_port_name_list + port_list
                elif signal_type == 3:
                    inout_port_name_list = inout_port_name_list + port_list

    #to_remove_names = ['tck', 'trst_n']
    to_remove_names = input_clk_rst_list
    clk_rst_list = []
    input_list_without_clk_rst = []
    for item in input_port_name_list:
        if item.strip() not in to_remove_names:
            input_list_without_clk_rst.append(item)
        else:
            clk_rst_list.append(item)

    #print("input_list: ", input_port_name_list)
    #print("output_list: ", output_port_name_list)
    #print("inout_list: ", inout_port_name_list)
    #print("input_list_without_clk&rst: ", input_list_without_clk_rst)

    return clk_rst_list,input_list_without_clk_rst,input_port_name_list,output_port_name_list ,inout_port_name_list


def tb_signal_list(input_file,input_clk_rst_list):
    m_input_index_list,m_input_port_list,m_output_index_list,m_output_port_list = tb_process_file(input_file)
    s_clk_rst_list,s_input_list_without_clk_rst,s_input_port_name_list,s_output_port_name_list ,s_inout_port_name_list = tb_process_file_write_single(input_file,input_clk_rst_list)

    print("m_input_index_list: ", m_input_index_list)
    print("m_input_port_list: ", m_input_port_list)
    print("m_output_index_list: ", m_output_index_list)
    print("m_output_port_list: ", m_output_port_list)

    print("s_clk_rst_list: ", s_clk_rst_list)
    print("s_input_list_without_clk_rst: ", s_input_list_without_clk_rst)
    print("s_input_port_name_list: ", s_input_port_name_list)
    print("s_output_port_name_list: ", s_output_port_name_list)
    print("s_inout_port_name_list: ", s_inout_port_name_list)

    input_port_list = m_input_port_list + [item.strip() for item in s_input_list_without_clk_rst]
    print("input_port_list: ", input_port_list)
    input_index_list = m_input_index_list
    for i in range(len(s_input_list_without_clk_rst)):
        input_index_list.append(1)
    print("input_index_list: ", input_index_list)

    output_port_list = m_output_port_list + [item1.strip() for item1 in s_output_port_name_list]
    print("output_port_list: ", output_port_list)
    output_index_list = m_output_index_list
    for j in range(len(s_output_port_name_list)):
        output_index_list.append(1)
    print("output_index_list: ", output_index_list)

    clk_rst_list = [item2.strip() for item2 in s_clk_rst_list]
    print("clk_rst_list: ", clk_rst_list)
    return clk_rst_list,input_port_list,input_index_list,output_port_list,output_index_list


def print_reg_wire(file_name,clk_rst_list,input_port_list,input_index_list,output_port_list,output_index_list,clk_signal):
    with open(file_name, 'w+') as file:
        content_1 = '''`timescale 1ns / 1ps
module tb();
'''
        content_2 = '''  
    initial
    begin
    $dumpon;   

    #0                                                                      
'''

        file.write(content_1)
        file.write("//----print the signal list----\n")
        if clk_rst_list:
            for clk_rst_port in clk_rst_list:
                file.write(f"reg {clk_rst_port};\n")
            file.write(f"\n")
        else:
            file.write("// verilog not have clk and rst signal\n")
        for input_idx, input_port in zip(input_index_list, input_port_list):
            file.write(f"reg [{input_idx-1}:0] {input_port};\n")
        file.write(f"\n")
        for output_idx, output_port in zip(output_index_list, output_port_list):
            file.write(f"wire [{int(output_idx)-1}:0] {output_port};\n")
        file.write(f"\n")


        if clk_signal:
            for clk_port in clk_signal:
                file.write("//----print always logic----\n")
                file.write(f"   always #5  {clk_port} = ~ {clk_port};\n")
            file.write(f"\n")
        else:
            file.write("// verilog not have clk signal\n")

        file.write("//----print signal initial----\n")
        file.write(content_2)
        if clk_rst_list:
            for clk_rst_port in clk_rst_list:
                file.write(f"   {clk_rst_port} =  1'd0;\n")
            file.write(f"\n")
        else:
            file.write("// verilog not have clk signal\n")
        for input_idx, input_port in zip(input_index_list, input_port_list):
            file.write(f"   {input_port} =  {input_idx}'d0;\n")

        if clk_rst_list:
            file.write("//----print rst release----\n")
            file.write(f"  #10\n")
            rst_list = [x for x in clk_rst_list if x not in clk_signal]
            for rst_port in rst_list:
                file.write(f"   {rst_port} =  1'd1;\n")
            file.write(f"\n")

        file.write("//----print signal assignment----\n")
    generate_verilog_random_values_new(file_name, 1000, input_port_list, input_index_list)

    with open(file_name, 'a+') as file:
        content_4 = '''
        #10000
        $dumpoff;
        $finish;
        end

'''
        content_5 = '''    
        //----print the fsdb file----
        initial begin
        $fsdbDumpfile("tb.fsdb");
        $fsdbDumpvars;
        end
'''

        file.write(content_4)
        file.write(content_5)
        file.write("//----print Module Instantiation----\n")
        file.write("data_rtl u_data_rtl(")
        #(file_name,clk_rst_list,input_port_list,input_index_list,output_port_list,output_index_list,clk_signal)
        if clk_rst_list:

            for clk_rst_signal in clk_rst_list:
                file.write(f"   .{clk_rst_signal}({clk_rst_signal}),\n")
        else:
            file.write("// verilog not have clk signal\n")
        for input_signal in input_port_list:
            file.write(f"   .{input_signal}({input_signal}),\n")
        for i,output_signal in enumerate(output_port_list):
            if i == len(output_port_list) - 1:
                file.write(f"   .{output_signal}({output_signal})\n")
            else:
                file.write(f"   .{output_signal}({output_signal}),\n")
        file.write(");")
        file.write("\n")
        file.write("endmodule ")

def main_function(input_verilog_file, output_tb_file,input_verilog_clk_rst_list,input_clk_signal_list):
    clk_rst_list, input_port_list, input_index_list, output_port_list, output_index_list = tb_signal_list(input_verilog_file, input_verilog_clk_rst_list)
    print_reg_wire(output_tb_file, clk_rst_list, input_port_list, input_index_list, output_port_list, output_index_list, input_clk_signal_list)

#调用函数生成 10 组随机值并写入到 tb.v 文件中
with open('tb_num_random.txt','a+',encoding='utf-8') as test:
   test.truncate(0)
#generate_verilog_random_values("tb_num_random.txt", 10,[8,7,3,5,6])
#generate_signal("tb_num_random.txt", [8,7,6,4,3],3)
#generate_module("tb_num_random.txt", [8,7,6])

#tb_process_file("data_rtl_netlist.v")
#process_file_write_single("data_rtl_netlist_merge.v")
#tb_input_output_extract("input [19:0] data_in;")
#tb_single_input_output("output error, rd, rd_err, code_err;")
#main_function("data_rtl_netlist_merge.v","print_tb_main.v",['tck', 'trst_n'],['tck'])