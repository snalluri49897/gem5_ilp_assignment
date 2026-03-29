#!/bin/bash
# extract_metrics.sh
# Extracts IPC, instruction count, cycle count, and branch stats from gem5 stats files.

RESULTS_DIR="/opt/gem5_ilp_assignment/results"

declare -A LABELS
LABELS["stats_inorder.txt"]="In-Order (No BP)"
LABELS["stats_branchpred.txt"]="In-Order (Tournament BP)"
LABELS["stats_superscalar.txt"]="Superscalar 4-wide O3"
LABELS["stats_smt.txt"]="SMT 2-thread O3"

echo "========================================"
echo "gem5 ILP Simulation Results Summary"
echo "========================================"
printf "%-30s %-12s %-15s %-15s %-15s %-15s\n" \
    "Configuration" "IPC" "Cycles" "Instructions" "BP Accuracy%" "Avg Latency"
echo "------------------------------------------------------------------------\
------------------------------------"

for FILE in stats_inorder.txt stats_branchpred.txt stats_superscalar.txt stats_smt.txt; do
    FPATH="$RESULTS_DIR/$FILE"
    if [ ! -f "$FPATH" ]; then
        echo "WARNING: $FILE not found, skipping."
        continue
    fi

    LABEL="${LABELS[$FILE]}"

    # Extract IPC
    IPC=$(grep "system.cpu.ipc " "$FPATH" | head -1 | awk '{print $2}')

    # Extract total cycles
    CYCLES=$(grep "system.cpu.numCycles " "$FPATH" | head -1 | awk '{print $2}')

    # Extract total committed instructions
    INSTS=$(grep "system.cpu.committedInsts " "$FPATH" | head -1 | awk '{print $2}')

    # Extract branch prediction accuracy
    BP_CORRECT=$(grep "system.cpu.branchPred.condPredicted " "$FPATH" 2>/dev/null | \
        head -1 | awk '{print $2}')
    BP_INCORRECT=$(grep "system.cpu.branchPred.condIncorrect " "$FPATH" 2>/dev/null | \
        head -1 | awk '{print $2}')

    if [ -n "$BP_CORRECT" ] && [ "$BP_CORRECT" -gt 0 ] 2>/dev/null; then
        BP_ACCURACY=$(echo "scale=2; (1 - $BP_INCORRECT / $BP_CORRECT) * 100" | bc)
    else
        BP_ACCURACY="N/A"
    fi

    # Average instruction latency (cycles / instructions)
    if [ -n "$CYCLES" ] && [ -n "$INSTS" ] && [ "$INSTS" -gt 0 ] 2>/dev/null; then
        AVG_LAT=$(echo "scale=3; $CYCLES / $INSTS" | bc)
    else
        AVG_LAT="N/A"
    fi

    printf "%-30s %-12s %-15s %-15s %-15s %-15s\n" \
        "$LABEL" "$IPC" "$CYCLES" "$INSTS" "$BP_ACCURACY" "$AVG_LAT"
done

echo "========================================"
echo "Extraction complete."
