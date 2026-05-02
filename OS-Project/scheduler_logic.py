from dataclasses import dataclass
from typing import List, Tuple
import copy

@dataclass
class Process:
    """Process data structure"""
    pid: int
    arrival_time: int
    burst_time: int
    remaining_time: int = None
    
    def __post_init__(self):
        if self.remaining_time is None:
            self.remaining_time = self.burst_time


class SchedulerSimulator:
    """Handles Round Robin and SRTF algorithms"""
    
    def __init__(self):
        self.processes = []
    
    def add_process(self, pid: int, arrival: int, burst: int):
        """Add a new process to the list"""
        self.processes.append(Process(pid, arrival, burst))
    
    def clear_processes(self):
        """Remove all processes"""
        self.processes.clear()
    
    def round_robin(self, quantum: int) -> Tuple[List, dict]:
        """
        Round Robin Algorithm with time quantum
        Returns: (gantt_chart, results_dictionary)
        """
        processes = copy.deepcopy(self.processes)
        processes.sort(key=lambda x: x.arrival_time)
        
        time = 0
        gantt = []
        ready_queue = []
        completed = 0
        n = len(processes)
        
        # Initialize results for each process
        results = {p.pid: {'arrival': p.arrival_time, 'burst': p.burst_time,
                          'completion': 0, 'turnaround': 0, 'waiting': 0, 'response': -1}
                  for p in processes}
        
        idx = 0
        current_process = None
        remaining_time = 0
        
        while completed < n:
            # Add newly arrived processes to ready queue
            while idx < n and processes[idx].arrival_time <= time:
                ready_queue.append(processes[idx])
                idx += 1
            
            # Get next process if none is running
            if current_process is None and ready_queue:
                current_process = ready_queue.pop(0)
                # Set response time (first time process gets CPU)
                if results[current_process.pid]['response'] == -1:
                    results[current_process.pid]['response'] = time - current_process.arrival_time
                remaining_time = min(quantum, current_process.remaining_time)
            
            # Execute current process
            if current_process:
                exec_time = 1
                gantt.append((current_process.pid, time, time + exec_time))
                time += exec_time
                remaining_time -= 1
                current_process.remaining_time -= 1
                
                # Check if process completed
                if current_process.remaining_time == 0:
                    results[current_process.pid]['completion'] = time
                    completed += 1
                    current_process = None
                # Check if quantum expired
                elif remaining_time == 0:
                    ready_queue.append(current_process)
                    current_process = None
            else:
                # CPU idle
                gantt.append(('Idle', time, time + 1))
                time += 1
        
        # Calculate Turnaround Time and Waiting Time
        for pid in results:
            results[pid]['turnaround'] = results[pid]['completion'] - results[pid]['arrival']
            results[pid]['waiting'] = results[pid]['turnaround'] - results[pid]['burst']
        
        return gantt, results
    
    def srtf(self) -> Tuple[List, dict]:
        """
        Shortest Remaining Time First (Preemptive)
        Returns: (gantt_chart, results_dictionary)
        """
        processes = copy.deepcopy(self.processes)
        processes.sort(key=lambda x: x.arrival_time)
        
        time = 0
        gantt = []
        completed = 0
        n = len(processes)
        
        # Initialize results
        results = {p.pid: {'arrival': p.arrival_time, 'burst': p.burst_time,
                          'completion': 0, 'turnaround': 0, 'waiting': 0, 'response': -1}
                  for p in processes}
        
        idx = 0
        current_process = None
        
        while completed < n:
            # Add newly arrived processes
            while idx < n and processes[idx].arrival_time <= time:
                idx += 1
            
            # Find process with smallest remaining time
            available = [p for p in processes[:idx] if p.remaining_time > 0]
            
            if available:
                available.sort(key=lambda x: x.remaining_time)
                shortest = available[0]
                
                # Preempt if a shorter process arrives
                if current_process != shortest:
                    current_process = shortest
                    # Set response time (first time process gets CPU)
                    if results[current_process.pid]['response'] == -1:
                        results[current_process.pid]['response'] = time - current_process.arrival_time
            
            # Execute the shortest process
            if current_process:
                gantt.append((current_process.pid, time, time + 1))
                time += 1
                current_process.remaining_time -= 1
                
                # Check if process completed
                if current_process.remaining_time == 0:
                    results[current_process.pid]['completion'] = time
                    completed += 1
                    current_process = None
            else:
                # CPU idle
                gantt.append(('Idle', time, time + 1))
                time += 1
        
        # Calculate Turnaround Time and Waiting Time
        for pid in results:
            results[pid]['turnaround'] = results[pid]['completion'] - results[pid]['arrival']
            results[pid]['waiting'] = results[pid]['turnaround'] - results[pid]['burst']
        
        return gantt, results
    
    def calculate_metrics(self, results: dict) -> Tuple[float, float, float]:
        """Calculate average Waiting Time, Turnaround Time, Response Time"""
        n = len(results)
        avg_wt = sum(r['waiting'] for r in results.values()) / n
        avg_tat = sum(r['turnaround'] for r in results.values()) / n
        avg_rt = sum(r['response'] for r in results.values()) / n
        return avg_wt, avg_tat, avg_rt