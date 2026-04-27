import re
from fileinput import lineno
from types import new_class
import tb_num_random
def write_line_to_file(file_path, content):
    with open(file_path, 'a') as file:
        file.write(content)
    print("finish")

content_1 = '''
`timescale 1ns / 1ps
module tb();
'''

content_2 = '''  
initial
begin
    $dumpon;                                                                         
'''

content_3 = '''
    #10000
    $dumpoff;
    $finish;
    end
    
    
'''
content_4 = '''    
    initial begin
        $fsdbDumpfile("tb.fsdb");
        $fsdbDumpvars;
    end
'''

content_5='''
endmodule 
'''

content_clk='''
    always #5 SIG_1 = ~SIG_1; 
'''
content_clk_2='''
    always #10 SIG_0 = ~SIG_0; 
'''
content_rst_clk_initial='''
    #0
    SIG_0 = 1'b0;
    SIG_1 = 1'b0;
    SIG_2 = 1'b0;
    #10
    SIG_2 = 1'b1;  
'''

#with open(r'print_tb.v','a+',encoding='utf-8') as test:
#    test.truncate(0)
#write_line_to_file('print_tb.v',content_1)
#tb_num_random.generate_signal('print_tb.v', [8,8,3])
#write_line_to_file('print_tb.v',content_2)
#tb_num_random.generate_verilog_random_values('print_tb.v', 4,[8,8,3])
#write_line_to_file('print_tb.v',content_3)
#write_line_to_file('print_tb.v',content_4)
#tb_num_random.generate_module('print_tb.v', [8,8,3])
#write_line_to_file('print_tb.v',content_5)

def print_tb_combine(file_name, signal_list_for_loop, loop_num,signal_list):
    reg_signal_num = len(signal_list_for_loop)
    with open(file_name, 'a+', encoding='utf-8') as test:
        test.truncate(0)
    write_line_to_file(file_name, content_1)
    tb_num_random.generate_signal(file_name, signal_list,reg_signal_num)

    write_line_to_file(file_name, content_2)
    tb_num_random.generate_verilog_random_values(file_name, loop_num, signal_list_for_loop)

    write_line_to_file(file_name, content_3)
    write_line_to_file(file_name, content_4)
    tb_num_random.generate_module(file_name, signal_list)

    write_line_to_file(file_name, content_5)



def print_tb_time(file_name, signal_list_for_loop, loop_num,signal_list,clk_num):
    reg_signal_num = len(signal_list_for_loop)
    with open(file_name, 'a+', encoding='utf-8') as test:
        test.truncate(0)
    write_line_to_file(file_name, content_1)
    tb_num_random.generate_signal(file_name, signal_list,reg_signal_num)

    write_line_to_file(file_name, content_clk)
    if clk_num != 0:
        write_line_to_file(file_name, content_clk_2)
    write_line_to_file(file_name, content_2)
    write_line_to_file(file_name, content_rst_clk_initial)
    tb_num_random.generate_verilog_random_values_time(file_name, loop_num, signal_list_for_loop,clk_num)

    write_line_to_file(file_name, content_3)
    write_line_to_file(file_name, content_4)
    tb_num_random.generate_module(file_name, signal_list)

    write_line_to_file(file_name, content_5)


#print_tb_combine('print_tb_abs.v', [8], 100,[8,8])
#print_tb_time('print_tb_mul.v', [1,1,32,32], 10,[1,1,32,32,64])

#print_tb_combine('print_tb.v', [8,3], 100,[8,3,8])
#print_tb_time('print_tb.v', [1,1,1,1,4,8,4,4], 100,[1,1,1,1,4,8,4,4,1,1,1,4,2])
#print_tb_time('print_tb.v', [1,1,1,1,1,4,4,4], 100,[1,1,1,1,1,1,4,4,4,1,1,1,4,2],1)
#print_tb_combine('print_tb.v', [8], 100,[8,1])








