import m5
from m5.objects import *

system = System()
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = '2GHz'
system.clk_domain.voltage_domain = VoltageDomain()
system.mem_mode = 'timing'
system.mem_ranges = [AddrRange('512MiB')]

# MinorCPU with larger caches to expose pipeline differences
system.cpu = MinorCPU()

system.membus = SystemXBar()
system.cpu.icache = Cache(size='32kB', assoc=4, tag_latency=1,
    data_latency=1, response_latency=1, mshrs=8, tgts_per_mshr=20)
system.cpu.dcache = Cache(size='32kB', assoc=4, tag_latency=1,
    data_latency=1, response_latency=1, mshrs=8, tgts_per_mshr=20)
system.cpu.icache.cpu_side = system.cpu.icache_port
system.cpu.dcache.cpu_side = system.cpu.dcache_port
system.cpu.icache.mem_side = system.membus.cpu_side_ports
system.cpu.dcache.mem_side = system.membus.cpu_side_ports
system.cpu.createInterruptController()

system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]
system.mem_ctrl.port = system.membus.mem_side_ports
system.system_port = system.membus.cpu_side_ports

binary = '/opt/gem5_ilp_assignment/workloads/ilp_benchmark'
system.workload = SEWorkload.init_compatible(binary)
process = Process()
process.cmd = [binary]
system.cpu.workload = process
system.cpu.createThreads()

root = Root(full_system=False, system=system)
m5.instantiate()
print("==> Config 2: MinorCPU in-order (larger cache, lower latency)")
exit_event = m5.simulate()
print(f"==> Done: {exit_event.getCause()}")
