#!/bin/bash

# Log Analyzer Script
# Scans logs/ for .log files and counts ERROR/WARNING lines

# Directorios relativos al workspace
LOG_DIR="logs"
REPORT_FILE="reports/log_summary.txt"
SAMPLE_LOG="logs/sample.log"

# Colors for terminal output
RED='\033[0;31m'
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Crear directorio logs si no existe
if [ ! -d "$LOG_DIR" ]; then
    mkdir -p "$LOG_DIR"
    echo -e "${CYAN}Directorio $LOG_DIR creado${NC}"
fi

# Crear directorio reports si no existe
if [ ! -d "reports" ]; then
    mkdir -p "reports"
    echo -e "${CYAN}Directorio reports creado${NC}"
fi

# Find all .log files
LOG_FILES=$(find "$LOG_DIR" -name "*.log" -type f 2>/dev/null)

# Si no hay archivos .log, crear sample.log con datos de ejemplo
if [ -z "$LOG_FILES" ]; then
    echo -e "${YELLOW}No se encontraron archivos .log en $LOG_DIR${NC}"
    echo -e "${CYAN}Creando $SAMPLE_LOG con datos de ejemplo...${NC}"
    
    cat > "$SAMPLE_LOG" << 'EOF'
2024-01-15 10:23:45 INFO Application started successfully
2024-01-15 10:24:12 ERROR Connection timeout to database server
2024-01-15 10:24:15 WARNING Retrying connection attempt 1/3
2024-01-15 10:24:18 INFO Connection established
2024-01-15 10:25:33 ERROR Failed to process request ID: 4521
2024-01-15 10:25:34 WARNING Memory usage at 85%
2024-01-15 10:26:01 INFO Request processed successfully
2024-01-15 10:30:22 ERROR Database query failed: syntax error
2024-01-15 10:30:23 WARNING Cache miss rate increasing
2024-01-15 10:35:00 INFO Scheduled maintenance started
2024-01-15 10:40:15 WARNING Disk space usage at 78%
2024-01-15 10:45:00 ERROR Failed to authenticate user
EOF
    
    echo -e "${GREEN}✓ Archivo sample.log creado${NC}"
    # Actualizar lista de archivos
    LOG_FILES=$(find "$LOG_DIR" -name "*.log" -type f 2>/dev/null)
fi

# Initialize counters
TOTAL_FILES=0
TOTAL_ERROR=0
TOTAL_WARNING=0
TOTAL_LINES=0

# Create report header
{
echo "========================================"
echo "     LOG ANALYZER REPORT"
echo "     Generated: $(date '+%Y-%m-%d %H:%M:%S')"
echo "========================================"
echo ""
} > "$REPORT_FILE"

# Process each log file
for LOG_FILE in $LOG_FILES; do
    TOTAL_FILES=$((TOTAL_FILES + 1))
    
    FILE_NAME=$(basename "$LOG_FILE")
    FILE_LINES=$(wc -l < "$LOG_FILE")
    FILE_ERROR=$(grep -c "ERROR" "$LOG_FILE" 2>/dev/null || echo 0)
    FILE_WARNING=$(grep -c "WARNING" "$LOG_FILE" 2>/dev/null || echo 0)
    
    TOTAL_LINES=$((TOTAL_LINES + FILE_LINES))
    TOTAL_ERROR=$((TOTAL_ERROR + FILE_ERROR))
    TOTAL_WARNING=$((TOTAL_WARNING + FILE_WARNING))
    
    # Add to report
    {
    echo "📄 File: $FILE_NAME"
    echo "   Total Lines: $FILE_LINES"
    echo "   ERROR:   $FILE_ERROR"
    echo "   WARNING: $FILE_WARNING"
    echo ""
    } >> "$REPORT_FILE"
    
    # Print to terminal
    echo -e "${CYAN}📄 $FILE_NAME${NC}"
    echo -e "   Total Lines: $FILE_LINES"
    echo -e "   ${RED}ERROR:   $FILE_ERROR${NC}"
    echo -e "   ${YELLOW}WARNING: $FILE_WARNING${NC}"
done

# Summary
{
echo "========================================"
echo "           SUMMARY"
echo "========================================"
echo "Total Files Analyzed: $TOTAL_FILES"
echo "Total Lines Processed: $TOTAL_LINES"
echo "Total ERROR entries:   $TOTAL_ERROR"
echo "Total WARNING entries: $TOTAL_WARNING"
echo "========================================"
} >> "$REPORT_FILE"

# Print summary to terminal
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}           SUMMARY${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "Total Files Analyzed: $TOTAL_FILES"
echo -e "Total Lines Processed: $TOTAL_LINES"
echo -e "${RED}Total ERROR entries:   $TOTAL_ERROR${NC}"
echo -e "${YELLOW}Total WARNING entries: $TOTAL_WARNING${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "Report saved to: ${CYAN}$REPORT_FILE${NC}"
