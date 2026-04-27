import re
import tb_num_random
import print_tb
import print_netlist
import print_netlist_main
import os

'''
1.打标//----xxxx----
2.合并行merge_lines
3.生成tb文件 print_tb
    然后将data_rtl_netlist_test_merge和print_tb_main导入print_tb_test进行vcs仿真
    查看是否有tb问题，无问题则继续
4.
'''


#print_netlist.preprocess_verilog_file_new("data_rtl_netlist.v",'data_rtl_netlist_temp.v')
#print_netlist.merge_lines('data_rtl_netlist_temp.v','data_rtl_netlist_merge.v')
#tb_num_random.main_function('data_rtl_netlist_merge.v','print_tb.v',[],[])


#print_netlist.find_unique_elements('data_rtl_netlist_merge.v','net_number.log')
#print_netlist.find_unique_cell_elements('data_rtl_netlist_merge.v','cell_number.log')


#print_netlist_main.print_hugenetlist('data_rtl_netlist_merge.v',0)
#print_netlist_main.print_hugenetlist('data_rtl_netlist_merge.v',1)
#print_netlist_main.print_good_huge('data_rtl_netlist_merge.v')

sign_list = print_netlist.collect_all_signal('./netlist_file/mul_netlist_32_merge.v')

