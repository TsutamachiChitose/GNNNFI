import random
import re
import tb_num_random
import print_tb


port_name,high_index, type = tb_num_random.tb_input_output_extract("input [19:0] data_in;")
print("input is (input [19:0] data_in;)")
print(f"signal high index is ({high_index}), signal type is ({type}) ,port name is ({port_name})")
print("\n")

print("input is (data_rtl_netlist_merge.v)")
tb_num_random.tb_process_file("data_rtl_netlist_merge.v")
print("\n")

single_port_name,single_type = tb_num_random.tb_single_input_output("input tck, trst_n, tms, tdi, so, bypass_sel, test;")
print(f"signal port name is ({single_port_name}), signal type is ({single_type})")
single_port_name_1,single_type_1 = tb_num_random.tb_single_input_output("output clock_dr, shift_dr, update_dr, tdo, tdo_en, extest, samp_load, sync_capture_en, sync_update_dr;")
print(f"signal port name is ({single_port_name_1}), signal type is ({single_type_1})")
print("\n")

print("input is (data_rtl_netlist_merge.v)")
clk_rst_list,input_list_without_clk_rst,input_port_name_list,output_port_name_list ,inout_port_name_list = tb_num_random.tb_process_file_write_single("data_rtl_netlist_merge.v",['tck', 'trst_n'])
print(f"input port number  is ({len(input_port_name_list)}), ouput port number  is ({len(output_port_name_list)}), inout port number  is ({len(inout_port_name_list)})")
print("\n")



'''
test

'''


clk_rst_list,input_port_list,input_index_list,output_port_list,output_index_list = tb_num_random.tb_signal_list("data_rtl_netlist_merge.v",['tck', 'trst_n'])
tb_num_random.print_reg_wire("print_tb_test.v",clk_rst_list,input_port_list,input_index_list,output_port_list,output_index_list,['tck'])





