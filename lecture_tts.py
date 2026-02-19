#!/usr/bin/env python3
"""
Lecture Text-to-Speech Generator with Voice Cloning
Converts lecture text to audio using your cloned voice
"""

import os
import sys
from pathlib import Path
from TTS.api import TTS
import argparse
from datetime import datetime


class LectureTTSGenerator:
    def __init__(self, speaker_wav_path=None, model_name="tts_models/multilingual/multi-dataset/xtts_v2"):
        """
        Initialize the TTS generator with voice cloning
        
        Args:
            speaker_wav_path: Path to reference audio (6-30 seconds of your voice)
            model_name: TTS model to use (default: XTTS-v2 for voice cloning)
        """
        print("🎤 Initializing TTS model...")
        print(f"   Model: {model_name}")
        
        # Initialize TTS with GPU support (Metal on Mac)
        self.tts = TTS(model_name, gpu=False)  # Set to False for CPU, True attempts GPU
        self.speaker_wav = speaker_wav_path
        
        if speaker_wav_path:
            print(f"   Voice reference: {speaker_wav_path}")
        else:
            print("   ⚠️  No voice reference provided - using default voice")
        
        print("✅ TTS model loaded successfully\n")
    
    def split_text(self, text, max_length=500):
        """
        Split text into manageable chunks (XTTS works best with shorter segments)
        
        Args:
            text: Input text to split
            max_length: Maximum characters per chunk
            
        Returns:
            List of text chunks
        """
        # Split by paragraphs first
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            # If paragraph is too long, split by sentences
            if len(para) > max_length:
                sentences = para.replace('!', '.').replace('?', '.').split('.')
                for sentence in sentences:
                    sentence = sentence.strip()
                    if not sentence:
                        continue
                    
                    if len(current_chunk) + len(sentence) < max_length:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence + ". "
            else:
                if len(current_chunk) + len(para) < max_length:
                    current_chunk += para + "\n\n"
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = para + "\n\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def generate_audio(self, text, output_path, language="en"):
        """
        Generate audio from text using voice cloning
        
        Args:
            text: Input text to convert
            output_path: Path to save the audio file
            language: Language code (default: "en")
        """
        print(f"📝 Processing text ({len(text)} characters)...")
        
        # Split text into chunks
        chunks = self.split_text(text)
        print(f"   Split into {len(chunks)} chunks")
        
        # Create temporary directory for chunk audio files
        temp_dir = Path(output_path).parent / "temp_chunks"
        temp_dir.mkdir(exist_ok=True)
        
        chunk_files = []
        
        # Generate audio for each chunk
        for i, chunk in enumerate(chunks, 1):
            print(f"   🎵 Generating chunk {i}/{len(chunks)}...", end='\r')
            
            chunk_output = temp_dir / f"chunk_{i:03d}.wav"
            
            try:
                if self.speaker_wav:
                    # Voice cloning mode
                    self.tts.tts_to_file(
                        text=chunk,
                        file_path=str(chunk_output),
                        speaker_wav=self.speaker_wav,
                        language=language
                    )
                else:
                    # Default voice mode
                    self.tts.tts_to_file(
                        text=chunk,
                        file_path=str(chunk_output),
                        language=language
                    )
                
                chunk_files.append(chunk_output)
            
            except Exception as e:
                print(f"\n   ⚠️  Error generating chunk {i}: {e}")
                continue
        
        print(f"\n   ✅ Generated {len(chunk_files)} audio chunks")
        
        # Concatenate all chunks
        print("   🔗 Concatenating audio chunks...")
        self._concatenate_audio(chunk_files, output_path)
        
        # Clean up temporary files
        print("   🧹 Cleaning up temporary files...")
        for f in chunk_files:
            f.unlink()
        temp_dir.rmdir()
        
        print(f"\n✅ Audio generated successfully: {output_path}")
        return output_path
    
    def _concatenate_audio(self, chunk_files, output_path):
        """
        Concatenate multiple audio files using pydub
        """
        try:
            from pydub import AudioSegment
            
            combined = AudioSegment.empty()
            for chunk_file in chunk_files:
                audio = AudioSegment.from_wav(str(chunk_file))
                combined += audio
            
            # Export as MP3
            combined.export(output_path, format="mp3", bitrate="128k")
            
        except ImportError:
            print("   ℹ️  pydub not available, using ffmpeg directly...")
            self._concatenate_with_ffmpeg(chunk_files, output_path)
    
    def _concatenate_with_ffmpeg(self, chunk_files, output_path):
        """
        Concatenate audio files using ffmpeg
        """
        import subprocess
        
        # Create file list for ffmpeg
        list_file = Path(output_path).parent / "concat_list.txt"
        with open(list_file, 'w') as f:
            for chunk in chunk_files:
                f.write(f"file '{chunk.absolute()}'\n")
        
        # Run ffmpeg
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', str(list_file),
            '-c:a', 'libmp3lame',
            '-b:a', '128k',
            '-y',  # Overwrite output
            str(output_path)
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        list_file.unlink()


def main():
    parser = argparse.ArgumentParser(
        description="Generate audio from lecture text using voice cloning"
    )
    parser.add_argument(
        'input_file',
        type=str,
        help='Path to input text file (markdown or txt)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='Output audio file path (default: same name as input with .mp3 extension)'
    )
    parser.add_argument(
        '-v', '--voice',
        type=str,
        help='Path to voice reference audio file (6-30 seconds of your voice)'
    )
    parser.add_argument(
        '-l', '--language',
        type=str,
        default='en',
        help='Language code (default: en)'
    )
    parser.add_argument(
        '--model',
        type=str,
        default='tts_models/multilingual/multi-dataset/xtts_v2',
        help='TTS model to use'
    )
    
    args = parser.parse_args()
    
    # Read input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"❌ Error: Input file not found: {input_path}")
        sys.exit(1)
    
    with open(input_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_suffix('.mp3')
    
    # Validate voice reference
    voice_ref = None
    if args.voice:
        voice_ref = Path(args.voice)
        if not voice_ref.exists():
            print(f"❌ Error: Voice reference file not found: {voice_ref}")
            sys.exit(1)
    
    # Generate audio
    print("=" * 60)
    print("🎓 Lecture Audio Generator")
    print("=" * 60)
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Length: {len(text):,} characters")
    print("=" * 60 + "\n")
    
    generator = LectureTTSGenerator(
        speaker_wav_path=str(voice_ref) if voice_ref else None,
        model_name=args.model
    )
    
    start_time = datetime.now()
    generator.generate_audio(text, str(output_path), language=args.language)
    duration = (datetime.now() - start_time).total_seconds()
    
    print("\n" + "=" * 60)
    print(f"⏱️  Processing time: {duration:.1f} seconds")
    print(f"📁 Output file size: {output_path.stat().st_size / 1024 / 1024:.1f} MB")
    print("=" * 60)


if __name__ == "__main__":
    main()
