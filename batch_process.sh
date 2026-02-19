#!/bin/bash

# Batch Lecture TTS Generator
# Process multiple lecture files at once

set -e

# Configuration
VOICE_REF="${VOICE_REF:-my_voice.wav}"
INPUT_DIR="${1:-./lectures}"
OUTPUT_DIR="${2:-./outputs}"
LANGUAGE="${LANGUAGE:-en}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=====================================${NC}"
echo -e "${BLUE}  Batch Lecture Audio Generator${NC}"
echo -e "${BLUE}=====================================${NC}"
echo ""

# Check if virtual environment is activated
if [[ -z "${VIRTUAL_ENV}" ]]; then
    echo -e "${YELLOW}⚠️  Virtual environment not activated${NC}"
    echo -e "${YELLOW}   Run: source venv/bin/activate${NC}"
    exit 1
fi

# Check if voice reference exists
if [[ ! -f "$VOICE_REF" ]]; then
    echo -e "${YELLOW}⚠️  Voice reference not found: $VOICE_REF${NC}"
    echo -e "${YELLOW}   Set VOICE_REF environment variable or use default${NC}"
    read -p "Continue without voice cloning? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
    VOICE_ARG=""
else
    VOICE_ARG="-v $VOICE_REF"
    echo -e "${GREEN}✅ Voice reference: $VOICE_REF${NC}"
fi

# Check input directory
if [[ ! -d "$INPUT_DIR" ]]; then
    echo -e "${RED}❌ Input directory not found: $INPUT_DIR${NC}"
    exit 1
fi

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Find all markdown and text files
FILES=($(find "$INPUT_DIR" -type f \( -name "*.md" -o -name "*.txt" \)))

if [[ ${#FILES[@]} -eq 0 ]]; then
    echo -e "${RED}❌ No lecture files found in $INPUT_DIR${NC}"
    echo -e "${YELLOW}   Looking for: *.md, *.txt${NC}"
    exit 1
fi

echo -e "${BLUE}Found ${#FILES[@]} lecture file(s)${NC}"
echo -e "${BLUE}Input:  $INPUT_DIR${NC}"
echo -e "${BLUE}Output: $OUTPUT_DIR${NC}"
echo ""

# Ask for confirmation
echo -e "${YELLOW}Files to process:${NC}"
for file in "${FILES[@]}"; do
    echo -e "  • $(basename "$file")"
done
echo ""

read -p "Proceed with batch processing? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled."
    exit 0
fi

echo ""
echo -e "${GREEN}Starting batch processing...${NC}"
echo ""

# Process each file
SUCCESS=0
FAILED=0
START_TIME=$(date +%s)

for i in "${!FILES[@]}"; do
    file="${FILES[$i]}"
    filename=$(basename "$file")
    name="${filename%.*}"
    output="$OUTPUT_DIR/${name}.mp3"
    
    echo -e "${BLUE}[$((i+1))/${#FILES[@]}] Processing: $filename${NC}"
    
    # Skip if output already exists
    if [[ -f "$output" ]]; then
        echo -e "${YELLOW}   ⚠️  Output exists, skipping: $output${NC}"
        continue
    fi
    
    # Run the TTS generator
    if python lecture_tts.py "$file" $VOICE_ARG -o "$output" -l "$LANGUAGE"; then
        echo -e "${GREEN}   ✅ Success: $output${NC}"
        ((SUCCESS++))
    else
        echo -e "${RED}   ❌ Failed: $filename${NC}"
        ((FAILED++))
    fi
    
    echo ""
done

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

# Summary
echo -e "${BLUE}=====================================${NC}"
echo -e "${GREEN}✅ Successful: $SUCCESS${NC}"
echo -e "${RED}❌ Failed: $FAILED${NC}"
echo -e "${BLUE}⏱️  Total time: ${MINUTES}m ${SECONDS}s${NC}"
echo -e "${BLUE}=====================================${NC}"

# List output files
if [[ $SUCCESS -gt 0 ]]; then
    echo ""
    echo -e "${GREEN}Generated audio files:${NC}"
    ls -lh "$OUTPUT_DIR"/*.mp3 2>/dev/null | awk '{printf "  %s  %s\n", $5, $9}' || true
fi
