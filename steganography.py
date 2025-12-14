"""
Image Steganography Application
This module implements LSB (Least Significant Bit) steganography to hide messages in BMP images.
Uses only basic Python capabilities without external libraries.
"""


class ImageSteganography:
    """
    A class to perform steganography operations on BMP images.
    Implements LSB encoding to hide messages in image pixels.
    """
    
    def __init__(self):
        """Initialize the steganography handler."""
        self.delimiter = "<<<END_OF_MESSAGE>>>"
        
    def read_bmp_image(self, filepath):
        """
        Read a BMP image file and extract pixel data.
        
        Args:
            filepath: Path to the BMP image file
            
        Returns:
            tuple: (header, pixel_data, width, height)
            
        Raises:
            ValueError: If file is not a valid BMP image
        """
        try:
            with open(filepath, 'rb') as file:
                # Read BMP header (54 bytes)
                header = file.read(54)
                
                # Verify BMP signature
                if header[0:2] != b'BM':
                    raise ValueError("Not a valid BMP file")
                
                # Extract image dimensions from header
                width = int.from_bytes(header[18:22], byteorder='little')
                height = int.from_bytes(header[22:26], byteorder='little')
                
                # Read pixel data
                pixel_data = bytearray(file.read())
                
                return header, pixel_data, width, height
        except FileNotFoundError:
            raise FileNotFoundError(f"Image file not found: {filepath}")
        except Exception as e:
            raise Exception(f"Error reading BMP file: {str(e)}")
    
    def write_bmp_image(self, filepath, header, pixel_data):
        """
        Write pixel data to a BMP image file.
        
        Args:
            filepath: Output file path
            header: BMP header bytes
            pixel_data: Modified pixel data
        """
        try:
            with open(filepath, 'wb') as file:
                file.write(header)
                file.write(pixel_data)
        except Exception as e:
            raise Exception(f"Error writing BMP file: {str(e)}")
    
    def text_to_binary(self, text):
        """
        Convert text to binary string representation.
        
        Args:
            text: String to convert
            
        Returns:
            str: Binary representation of text
        """
        binary_string = ""
        for character in text:
            # Convert each character to 8-bit binary
            binary_char = bin(ord(character))[2:].zfill(8)
            binary_string += binary_char
        return binary_string
    
    def binary_to_text(self, binary_string):
        """
        Convert binary string back to text.
        
        Args:
            binary_string: Binary string to convert
            
        Returns:
            str: Decoded text
        """
        text = ""
        # Process 8 bits at a time
        for i in range(0, len(binary_string), 8):
            byte = binary_string[i:i+8]
            if len(byte) == 8:
                text += chr(int(byte, 2))
        return text
    
    def calculate_capacity(self, pixel_data):
        """
        Calculate maximum message capacity in bytes.
        
        Args:
            pixel_data: Image pixel data
            
        Returns:
            int: Maximum message length in characters
        """
        # Each byte can hide 1 bit, so 8 bytes needed per character
        max_bits = len(pixel_data)
        max_chars = max_bits // 8
        # Account for delimiter
        delimiter_length = len(self.delimiter)
        return max_chars - delimiter_length
    
    def encode_message(self, image_path, message, output_path):
        """
        Hide a message in an image using LSB steganography.
        
        Args:
            image_path: Path to input image
            message: Message to hide
            output_path: Path for output image
            
        Returns:
            bool: True if successful
            
        Raises:
            ValueError: If message is too long for image
        """
        # Read the image
        header, pixel_data, width, height = self.read_bmp_image(image_path)
        
        # Add delimiter to mark end of message
        full_message = message + self.delimiter
        
        # Check capacity
        capacity = self.calculate_capacity(pixel_data)
        if len(full_message) > capacity:
            raise ValueError(
                f"Message too long. Maximum capacity: {capacity} characters. "
                f"Message length: {len(full_message)} characters."
            )
        
        # Convert message to binary
        binary_message = self.text_to_binary(full_message)
        
        # Encode message into pixel data
        data_index = 0
        for i in range(len(binary_message)):
            if data_index >= len(pixel_data):
                break
                
            # Get current pixel byte
            pixel_byte = pixel_data[data_index]
            
            # Get current message bit
            message_bit = int(binary_message[i])
            
            # Modify LSB of pixel byte
            # Clear the LSB and set it to message bit
            pixel_byte = (pixel_byte & 0xFE) | message_bit
            
            # Update pixel data
            pixel_data[data_index] = pixel_byte
            data_index += 1
        
        # Write modified image
        self.write_bmp_image(output_path, header, pixel_data)
        
        return True
    
    def decode_message(self, image_path):
        """
        Extract hidden message from an image.
        
        Args:
            image_path: Path to image with hidden message
            
        Returns:
            str: Extracted message
            
        Raises:
            ValueError: If no message found or image corrupted
        """
        # Read the image
        header, pixel_data, width, height = self.read_bmp_image(image_path)
        
        # Extract binary data from LSBs
        binary_message = ""
        for i in range(len(pixel_data)):
            # Extract LSB from each byte
            lsb = pixel_data[i] & 1
            binary_message += str(lsb)
        
        # Convert binary to text
        decoded_text = ""
        for i in range(0, len(binary_message), 8):
            byte = binary_message[i:i+8]
            if len(byte) == 8:
                char = chr(int(byte, 2))
                decoded_text += char
                
                # Check if we've reached the delimiter
                if decoded_text.endswith(self.delimiter):
                    # Remove delimiter and return message
                    message = decoded_text[:-len(self.delimiter)]
                    return message
        
        raise ValueError("No valid message found in image")


def read_message_from_file(filepath):
    """
    Read message from a text file.
    
    Args:
        filepath: Path to text file
        
    Returns:
        str: File contents
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Message file not found: {filepath}")
    except Exception as e:
        raise Exception(f"Error reading message file: {str(e)}")


def save_message_to_file(message, filepath):
    """
    Save extracted message to a text file.
    
    Args:
        message: Message to save
        filepath: Output file path
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(message)
    except Exception as e:
        raise Exception(f"Error saving message: {str(e)}")


def display_menu():
    """Display the main menu."""
    print("\n" + "="*60)
    print(" IMAGE STEGANOGRAPHY APPLICATION")
    print("="*60)
    print("\n1. Hide message in image (Encode)")
    print("2. Extract message from image (Decode)")
    print("-"*60)


def encode_mode(stego):
    """
    Handle encoding mode - hide message in image.
    
    Args:
        stego: ImageSteganography instance
    """
    print("\n--- ENCODE MODE ---")
    
    # Get input image path
    input_image = input("Enter input image path (BMP format): ").strip()
    
    # Get message manually
    print("\nEnter your message (press Enter twice to finish):")
    lines = []
    while True:
        line = input()
        if line == "" and len(lines) > 0 and lines[-1] == "":
            break
        lines.append(line)
    message = "\n".join(lines[:-1])  # Remove last empty line
    
    if not message:
        print("Error: Message cannot be empty!")
        return
    
    # Auto-generate output filename in encrypted_images folder
    import os
    from datetime import datetime
    
    # Create encrypted_images folder if it doesn't exist
    output_folder = "encrypted_images"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Get base filename without extension
    base_name = os.path.splitext(os.path.basename(input_image))[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_image = os.path.join(output_folder, f"encrypted_{base_name}_{timestamp}.bmp")
    
    # Encode message
    try:
        print("\nEncoding message...")
        stego.encode_message(input_image, message, output_image)
        print(f"Success! Message hidden in: {output_image}")
        print(f"Message length: {len(message)} characters")
    except Exception as e:
        print(f"Error: {e}")


def decode_mode(stego):
    """
    Handle decoding mode - extract message from image.
    
    Args:
        stego: ImageSteganography instance
    """
    print("\n--- DECODE MODE ---")
    
    # Get input image path
    input_image = input("Enter image path with hidden message: ").strip()
    
    # Decode message
    try:
        print("\nExtracting message...")
        message = stego.decode_message(input_image)
        
        print("\n" + "="*60)
        print("EXTRACTED MESSAGE:")
        print("="*60)
        print(message)
        print("="*60)
        
        # Auto-save to file in extracted_messages folder
        import os
        from datetime import datetime
        
        # Create extracted_messages folder if it doesn't exist
        output_folder = "extracted_messages"
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        
        base_name = os.path.splitext(os.path.basename(input_image))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_folder, f"extracted_{base_name}_{timestamp}.txt")
        
        save_message_to_file(message, output_file)
        print(f"\nMessage automatically saved to: {output_file}")
            
    except Exception as e:
        print(f"Error: {e}")


def main():
    """Main application entry point."""
    stego = ImageSteganography()
    
    print("\nWelcome to Image Steganography Application!")
    print("This application hides secret messages in BMP images.")
    
    while True:
        display_menu()
        choice = input("Enter your choice (1 or 2): ").strip()
        
        if choice == "1":
            encode_mode(stego)
        elif choice == "2":
            decode_mode(stego)
        else:
            print("\nInvalid choice! Please enter 1 or 2.")


if __name__ == "__main__":
    main()
