from collections import deque
import random

random.seed(42)

class PageReplacement:
    def __init__(self, num_frames, reference_string, algorithm_name):
        self.num_frames = num_frames        #  Number of frames in the physical memory: 30, 60, 90, 120, 150
        self.ref_string = reference_string  # generated reference string Random, Locality, My_Proposed
        self.algorithm = algorithm_name     # 'FIFO', 'Optimal', 'ARB', 'ARBD'
        
        # Queue and dictionary to record pages information in frames
        self.frame_list = deque(maxlen=num_frames)  # record the order of page entry in the frame (mainly for FIFO, but also for recording), and store page information in the self.frames dictionary
        self.frames = {}                            # {page_number: (load_time, last_ref_time, dirty_bit, ref_bits)}

        # Metrics
        self.page_faults = 0             # +1 when page fault happens +1
        self.interrupts = 0              # +1 when page fault or timer interrupt happens
        self.disk_writes = 0             # +1 when dirty page is replaced
        self.current_time = 0            # the current index in the reference string

        # Simulation parameters
        self.time_quantum = 1000         # Assume timer interrupt happens every 1000 references (for additional reference bits)
        self.disk_writes_cost = 500      # Cost of each disk write
        self.interrupt_cost = 10         # Cost of each interrupt

        # for Optimal 
        self.next_use = None
        if self.algorithm == 'Optimal':
            self._preprocess_optimal()

    def _preprocess_optimal(self):
        # check every page's next use index in the reference string 
        referenceStrLen = len(self.ref_string)
        self.next_use = [{} for _ in range(referenceStrLen + 1)] 
        # next_use[i] stores the next use index for each page starting from index i

        # Traverse the reference string backwards to easily determine the "next" occurrence index
        for i in range(referenceStrLen - 1, -1, -1):
            page = self.ref_string[i]
            # copy the next use dictionary of i+1
            self.next_use[i] = self.next_use[i+1].copy()
            # Update the next use index for the current page (i itself)
            self.next_use[i][page] = i

    def _page_fault_handler(self, page):
        self.page_faults += 1
        self.interrupts += self.interrupt_cost
        
        evicted_page = None
        
        if len(self.frames) >= self.num_frames:
            # memory is full, need to choose a victim page
            evicted_page = self._choose_victim()
            if evicted_page is not None:
                # Check dirty bit, if it's a dirty page, count it as a disk write
                if self.frames[evicted_page][2]:     # if is dirty_bit
                    self.disk_writes += 1
                self.frames.pop(evicted_page, None)  # remove the evicted page from information dictionary
                self.frame_list.remove(evicted_page) # remove the evicted page from queue

        # load new page (assume new page is clean, dirty_bit=False)
        self.frames[page] = (self.current_time, self.current_time, False, 0)    # (load_time, last_ref_time, dirty_bit, ref_bits)
        self.frame_list.append(page) # add the new page to the queue

        # simulate the page being dirty during reference
        if random.random() < 0.1: # assume 10% chance is a write operation
             self.frames[page] = (self.frames[page][0], self.current_time, True, self.frames[page][3] | 0b10000000)
             
        return evicted_page

    def _choose_victim(self):
        # choose a victim page based on the selected algorithm
        if self.algorithm == 'FIFO':
            # FIFO: choose the page that has been in memory the longest
            return self.frame_list[0] 
        
        elif self.algorithm == 'Optimal':
            # Optimal: choose the page that will not be used for the longest period of time in the future
            farthest_page = -1
            farthest_distance = -1
            
            # using the preprocessed lookup table, starting from self.current_time
            current_lookup_table = self.next_use[self.current_time] 
            
            for page in self.frame_list:
                if page not in current_lookup_table:
                    # if page not in current_lookup_table, it will never be used again in the future, it is the best choice
                    return page
                # else choose the page with the farthest next use index
                next_use_index = current_lookup_table[page]
                distance = next_use_index - self.current_time

                if distance > farthest_distance:
                    farthest_distance = distance
                    farthest_page = page
            
            return farthest_page

        elif self.algorithm == 'ARB':
            # choose the page with the lowest 'score' (composed of 8 bits of reference bits)
            min_ref_bits = float('inf')
            victim = None
            for page in self.frame_list:
                ref_bits = self.frames[page][3]
                if ref_bits < min_ref_bits:
                    min_ref_bits = ref_bits
                    victim = page

            return victim

        elif self.algorithm == 'ARBD':
            # choose the page with the lowest 'score' (weighted by dirty bit and 8 bits of reference bits)
            min_score = float('inf')
            victim = None
            for page in self.frame_list:
                ref_bits = self.frames[page][3]
                score = self.frames[page][2] * (2**8)           # dirty bit is the most important factor, has the highest weight
                for i in range(8):
                    score += ((ref_bits >> i) & 1) * (2**(7-i)) # the newer the reference bit, has the higher weight
                if score < min_score:
                    min_score = score
                    victim = page

            return victim
        
        return None

    def _clock_interrupt_handler(self):
        # deal with timer interrupt (for ARB and ARBD), regularly right shift by 1 bit
        if self.algorithm == 'ARB' or self.algorithm == 'ARBD':
            self.interrupts += self.interrupt_cost      # timer interrupt is an OS intervention, count as an interrupt
            for page, (lt, lrt, db, rb) in self.frames.items():
                self.frames[page] = (lt, lrt, db, rb >> 1) # update reference bits

    def simulate(self):
        for i, page in enumerate(self.ref_string):
            self.current_time = i

            # if algorithm is ARB or ARBD, check timer interrupt happens
            if self.current_time > 0 and self.current_time % self.time_quantum == 0:
                 self._clock_interrupt_handler()

            if page not in self.frames:
                # if page isn't in information dict(or queue), page fault happens
                self._page_fault_handler(page)
            else:
                # if page is in frames, update last_ref_time and ref_bits according to the information dict
                load_time, last_ref_time, dirty_bit, ref_bits = self.frames[page]
                last_ref_time = self.current_time 
                
                # when algorithm is ARB or ARBD, set the MSB to 1
                if self.algorithm == 'ARB' or self.algorithm == 'ARBD':
                    ref_bits = ref_bits | 0b10000000 # set the 8th bit to 1

                # simulate write operation (randomly set as dirty page again)
                if random.random() < 0.1:
                    dirty_bit = True

                self.frames[page] = (load_time, last_ref_time, dirty_bit, ref_bits)
                
        #  cost is defined by the number of interrupts required and the number of pages needed to be written back to the disk
        total_cost = self.interrupts + self.disk_writes * self.disk_writes_cost
        
        return {
            'Algorithm': self.algorithm,
            'Frames': self.num_frames,
            'Page_Faults': self.page_faults,
            'Interrupts': self.interrupts,
            'Disk_Writes': self.disk_writes,
            'Total_Cost': total_cost
        }