########################################################################################################################
#######这是用于测试print_netlist中特定莫格函数的py程序
########################################################################################################################
import re
from fileinput import lineno
from types import new_class
import print_netlist

########################################################################################################################
#######测试区域
########################################################################################################################

#print_netlist.print_wire('mul_netlist_32.v','test.v')
#print_netlist.print_netlist('mul_netlist_32.v','test.v')
#print_netlist.collect_signal_wire_file('riscv_cpu_netlist_merge.v')
#3811个单端口wire
#后面把2045个单端口化的多端口wire也加上去了，总共5856
#print_netlist.collect_multi_wire_file('mul_netlist_32_merge.v')
#2045个单端口化的多端口wire

#将分行的netlist合并
with open('test.v','a+',encoding='utf-8') as test:
   test.truncate(0)
#print_netlist.merge_lines('riscv_cpu_netlist.v','test.v')

#print_netlist.merge_lines('spi_drive_netlist.v','spi_drive_netlist_merge.v')
#对比netlist
#print_netlist.find_unique_elements('spi_drive_netlist_merge.v', 'net_report.txt')

#print_netlist.print_good('spi_drive_netlist_merge.v', 'test.v')
#print_netlist.replace_to_0('test.v','spi_drive_netlist_merge.v')
#list1=print_netlist.extract_signals_from_v_file('spi_drive_netlist_merge.v')
#print(list1)
#clk_rst_list = print_netlist.find_clk_rst(list1)
#print(clk_rst_list)
#list1=print_netlist.extract_signals_from_v_file('mul_netlist_8.v')
#print(list1)

#print_netlist.merge_lines('async_fifo_netlist.v','async_fifo_netlist_merge.v')
#print_netlist.find_unique_elements('async_fifo_netlist_merge.v', 'net_report_fifo.txt')
#print_netlist.print_good('async_fifo_netlist_merge.v', 'test.v')

#print_netlist.merge_lines('i2c_drive_netlist.v','i2c_drive_netlist_merge.v')
#print_netlist.find_unique_elements('i2c_drive_netlist_merge.v', 'net_report_i2c.txt')
#print_netlist.print_good('i2c_drive_netlist_merge.v', 'test.v')
#print_netlist.extract_signals_from_v_file('i2c_drive_netlist_merge.v')

#print_netlist.merge_lines('FFT_netlist.v','FFT_netlist_1.v')
#print_netlist.find_unique_elements('FFT_netlist.v', 'net_report_FFT.txt')
#print_netlist.print_good('FFT_netlist_merge.v', 'test.v')
#list_1 = print_netlist.extract_gate_names('FFT_netlist_merge.v')
#print(list_1)
#print(len(list_1))
#list_2 = print_netlist.extract_elements_cell_from_file('cell_report_FFT.txt')
#print(list_2)
#print_netlist.find_unique_cell_elements('FFT_netlist_merge.v','cell_report_FFT.txt')

#gate_names = print_netlist.extract_gate_names_from_time_report('cpu_testtiming.log')
#print(gate_names)
#print(len(gate_names))

#print_netlist.compare_lists('FFT_testtiming.log','FFT_netlist_merge.v','Critical Path.txt')
#print_netlist.find_unique_elements('async_fifo_netlist_merge.v', 'net_report_fifo.txt')
#print_netlist.find_unique_elements('async_fifo_netlist_merge_jiagu.v', 'net_report_fifo.txt')
#print_netlist.print_good('async_fifo_netlist_merge_jiagu.v', 'test.v')

#print_netlist.merge_lines('async_fifo_netlist.v','async_fifo_netlist_merge_test.v')
#print_netlist.print_good('async_fifo_netlist_jiagu_1_4.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('async_fifo_netlist_merge.v')
#print_netlist.merge_lines('data_rtl_netlist_arbsp.v','data_rtl_netlist_arbsp_merge.v')


##1.merge lines
#print_netlist.merge_lines('data_rtl_netlist_ADD.v','data_rtl_netlist_ADD_merge.v')
#print_netlist.merge_lines('data_rtl_netlist_absval.v','data_rtl_netlist_absval_merge.v')
#print_netlist.merge_lines('data_rtl_netlist_bine.v','data_rtl_netlist_bine_merge.v')
#print_netlist.merge_lines('data_rtl_netlist_bsh.v','data_rtl_netlist_bsh_merge.v')
#print_netlist.merge_lines('data_rtl_netlist_arbdp.v','data_rtl_netlist_arbdp_merge.v')


##2.check the number of signal
#print_netlist.print_good('data_rtl_netlist_ADD_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_ADD_merge.v')
#print_netlist.print_good('data_rtl_netlist_absval_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_absval_merge.v')
#print_netlist.print_good('data_rtl_netlist_bine_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_bine_merge.v')
#print_netlist.print_good('data_rtl_netlist_bsh_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_bsh_merge.v')
#print_netlist.print_good('data_rtl_netlist_arbdp_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_arbdp_merge.v')
#print_netlist.print_good('data_rtl_netlist_arbsp_merge.v', 'test.v')
#sign_list = print_netlist.collect_all_signal('data_rtl_netlist_arbsp_merge.v')



########################################################################################################################
#######测试结果
########################################################################################################################
#print_netlist.convert_vector_to_individual_ports("input [1:0] a;")
#输出['input a[1];', 'input a[0];']

#convert_vector_to_individual_ports("DFFRXL p_reg_3_ ( .D(mult_x_1_n1 ), .CK(clk), .RN(rst_n), .Q(p[3]) );")
#输出 ['mult_x_1_n1', 'clk', 'rst_n', 'p[3]']
#输出 mult_x_1_n1 , clk, rst_n, p[3] （数据类型都是str，上面的是list[str]）
#输出 DFFRXL
#输出 p_reg_3_

#extract_variables("wire N0, N1, N2, mult_x_1_n1, n4, n5;")
#输出['N0', 'N1', 'N2', 'mult_x_1_n1', 'n4', 'n5;']

#process_file('mul_test_modified.v')
#输出['input a[1];', 'input a[0];']
#输出['input b[1];', 'input b[0];']
#输出['output p[3];', 'output p[2];', 'output p[1];', 'output p[0];']

#process_file_write('mul_test_modified.v','test.v')
#输出input a[1];
#输出input a[0];
#输出input b[1];

##print_netlist.match('input rst_n, clk;')
#print(print_netlist.match('input rst_n, clk;'))
#输出['rst_n', 'clk']

#process_file_write_single('mul_netlist_big.v','test_big.v')
#输出input rst_n;
#输出input clk;

#process_file_write_netlistgate('mul_test_modified.v','test.v')
#输出 $fwrite(file, "DFFRXL p_reg_3_ ( %b, clk, rst_n, %b );\n",mult_x_1_n1, p[3]);

#convert_netlist_to_wirteoutput("NAND2XL U11 ( .A(b[1]), .B(a[1]), .Y(n4) );")
#输出 DFFRXL p_reg_3_ ( %b, clk, rst_n, %b );
#需要的输出 "DFFRXL p_reg_3_ ( %b, clk, rst_n, %b);\n",mult_x_1_n1, p[3]

#print_port_write("input [1:0] a;")
#print_port_write_1('mul_test_modified.v','test.v')
#$fwrite(file, "input a[1] %b\n,"a[1]);
#$fwrite(file, "input a[0] %b\n,"a[0]);


#print_netlist.preprocess_verilog_file_new("./circult_netlist/riscv_cpu_netlist.v","./test_1.v")
#print_netlist.preprocess_verilog_file_new("./data_rtl/data_rtl_netlist.v","data_rtl_netlist")


#test = "  AOI2BB2XL U8 ( .B0(SIG_1[1]), .B1(SIG_1[0]), .A0N(SIG_1[1]), .A1N(SIG_1[0]), "
#gate_pattern = re.compile(r'^\s*[A-Za-z_]\w*\s+[A-Za-z_]\w*\s*\(')
#if gate_pattern.match(test):
#   print("yes")
#else:
#   print("no")

#sign_list = print_netlist.collect_all_signal('data_rtl_netlist.v')
#print_netlist.find_unique_cell_elements('data_rtl_netlist_merge.v','./syn_data/cell_number.log')
#print_netlist.extract_signals_from_v_file('data_rtl_netlist_merge.v')
print_netlist.find_unique_elements('data_rtl_netlist.v','./syn_data/net_number.log')