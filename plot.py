import os
import matplotlib.pyplot as plt

def plot_and_export_results(results, output_dir='plots'):

    os.makedirs(output_dir, exist_ok=True)

    # group results by Test_String then Algorithm
    tests = {}
    for r in results:
        t = r.get('Test_String', 'Unknown')
        a = r.get('Algorithm', 'Unknown')
        tests.setdefault(t, {}).setdefault(a, []).append(r)

    # plotting style helpers
    colors = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple', 'tab:brown']
    markers = ['o', 's', '^', 'D', 'v', 'x']

    for test_name, alg_map in tests.items():
        # sort items for each algorithm by Frames
        alg_sorted = {alg: sorted(items, key=lambda x: x['Frames']) for alg, items in alg_map.items()}

        # collect all unique frames for xticks
        all_frames = sorted({f for items in alg_sorted.values() for f in (it['Frames'] for it in items)})

        # helper to plot a metric for all algorithms
        def plot_metric(metric_key, ylabel, suffix):
            plt.figure(figsize=(8, 5))
            for idx, (alg, items) in enumerate(alg_sorted.items()):
                frames = [it['Frames'] for it in items]
                values = [it.get(metric_key, 0) for it in items]
                color = colors[idx % len(colors)]
                marker = markers[idx % len(markers)]
                plt.plot(frames, values, label=alg, marker=marker, color=color)
            plt.xlabel('Frames')
            plt.ylabel(ylabel)
            plt.title(f"{test_name} : {ylabel} vs Frames (all algorithms)")
            if all_frames:
                plt.xticks(all_frames)
            plt.grid(True, linestyle='--', alpha=0.4)
            plt.legend()
            png_path = os.path.join(output_dir, f"{test_name}_{suffix}.png")
            plt.tight_layout()
            plt.savefig(png_path)
            plt.close()

        # Plot Page Faults, Interrupts, Disk Writes with all algorithms on the same figure
        plot_metric('Page_Faults', 'Page Faults', 'PF')
        plot_metric('Interrupts', 'Interrupts', 'INT')
        plot_metric('Disk_Writes', 'Disk Writes', 'DW')
        plot_metric('Total_Cost', 'Total Cost', 'Cost')

        # export per-algorithm CSV files
        for alg, items in alg_sorted.items():
            csv_path = os.path.join(output_dir, f"{test_name}_{alg}.csv")
            try:
                with open(csv_path, 'w', encoding='utf-8') as f:
                    f.write("Frames,Page_Faults,Interrupts,Disk_Writes,Total_Cost\n")
                    for it in items:
                        f.write(f"{it['Frames']},{it['Page_Faults']},{it['Interrupts']},{it['Disk_Writes']},{it['Total_Cost']}\n")
            except Exception as e:
                print(f"can't write {csv_path}: {e}")