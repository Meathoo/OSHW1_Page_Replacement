from plot import plot_and_export_results
from page_replacement import PageReplacement
from reference_string import generate_reference_string

def main():
    PAGE_RANGE = (1, 1500)                                 # Reference string: 1~1,500 
    NUM_REFERENCES = 300000                                # Number of memory references: At least 300,000 references
    FRAME_SIZES = [30, 60, 90, 120, 150]                   # Number of frames in the physical memory: 30, 60, 90, 120, 150 
    ALGORITHMS = ['FIFO', 'Optimal', 'ARB', 'ARBD']        # implement THREE algorithms for comparison:
    TEST_STRINGS = ['Random', 'Locality', 'GroupedRepeat'] # Three test reference strings
    
    results = []
    
    for test_name in TEST_STRINGS:
        ref_string = generate_reference_string(test_name, NUM_REFERENCES, PAGE_RANGE) # generate reference string
        print(f"Reference string for {test_name}:\n{ref_string}")
        for algorithm in ALGORITHMS:
            for frames in FRAME_SIZES:
                print(f"Simulating {algorithm} with {frames} frames on {test_name}")
                
                simulator = PageReplacement(frames, ref_string, algorithm)
                result = simulator.simulate()                         # simulate page replacement
                # print(f"Result: {result}")                          # format {'Algorithm': string, 'Frames': int, 'Page_Faults': int, 'Interrupts': int, 'Disk_Writes': int, 'Total_Cost': int}
                results.append({'Test_String': test_name, **result})  # combine 2 dict and append to results
    plot_and_export_results(results) # plot results

if __name__ == '__main__':
    main()