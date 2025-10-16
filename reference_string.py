import random
random.seed(42)

def generate_reference_string(test_type, num_references, page_range):
    max_page = page_range[1]
    ref_string = []

    if test_type == 'Random':
        # Random: Pick number from 1 to max_page(1500) until reach num_references(300000)
        ref_string = [random.randint(1, max_page) for _ in range(num_references)]

    elif test_type == 'Locality':
        #  Locality: Simulate procedure calls. Each procedure refers to a small subset of the string
        locality_lower_bound = 200
        locality_upper_bound = 350 # [200, 350] continuous pages
        current_ref_count = 0
        while current_ref_count < num_references:
            # randomly choose a locality range 
            # e.g., 20~200, 123~303
            start_page = random.randint(1, max_page - locality_upper_bound)
            end_page = start_page + random.randint(locality_lower_bound, locality_upper_bound)
            
            # Simulate procedure references within this locality
            procedure_references = random.randint(2000, 5000) 
            
            for _ in range(procedure_references):
                if current_ref_count >= num_references:
                    break
                ref_string.append(random.randint(start_page, end_page))
                current_ref_count += 1
    
    elif test_type == 'GroupedRepeat':
        # My_Proposed: Grouped Repeated Writes
        
        CHUNK_SIZE = 300       # group max_page(1500) into chunks of 300 pages
        WRITE_PASSES = 15      # repeatly reference same pages in each chunk for 15 times
        SCAN_LENGTH = 120      # scan 120 unrelated pages between chunks (force FIFO replace the dirty pages)
        
        # group pages into chunks
        all_max_page = list(range(1, max_page + 1))
        chunks = [all_max_page[i:i + CHUNK_SIZE] for i in range(0, max_page, CHUNK_SIZE)] # [[1-50], [51-100], ...]
        
        current_ref_count = 0
        
        while current_ref_count < num_references:               # do until reach num_references(300000)
            # Stage A: repeated writes within each chunk
            for chunk in chunks:                                # e.g., [1-300], [301-600], ...
                if current_ref_count >= num_references:         # Ignore(terminate condition)
                    break
                # let dirty pages be frequently appeared in each chunk
                for _ in range(WRITE_PASSES): 
                    random.shuffle(chunk)                       # shuffle the chunk
                    for page in chunk:                          # [1,300,2,299,...,1,300,299,... * WRITE_PASSES]
                        if current_ref_count >= num_references: # Ignore(terminate condition)
                            break
                        ref_string.append(page) 
                        current_ref_count += 1
                        
            # Stage B: Introduce new, unrelated references (force replacements)
            # Scan SCAN_LENGTH(120) pages that are not in the previous chunks
            if current_ref_count >= num_references:
                break
            # randomly choose a scan start point
            scan_start = random.randint(1, max_page - SCAN_LENGTH) 
            for i in range(scan_start, scan_start + SCAN_LENGTH):
                if current_ref_count >= num_references: # Ignore(terminate condition)
                    break
                ref_string.append(i)
                current_ref_count += 1

    print(f"Generated {test_type} reference string")
    return ref_string