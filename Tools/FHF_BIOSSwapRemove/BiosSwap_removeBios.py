# INTEL CONFIDENTIAL
# Copyright 2016 - 2021 Intel Corporation
#
# The source code contained or described herein and all documents related to the source code ("Material") are owned by Intel Corporation or its suppliers or licensors. Title to the Material remains with Intel Corporation or its suppliers and licensors. The Material contains trade secrets and proprietary and confidential information of Intel or its suppliers and licensors. The Material is protected by worldwide copyright and trade secret laws and treaty provisions. No part of the Material may be used, copied, reproduced, modified, published, uploaded, posted, transmitted, distributed, or disclosed in any way without Intel's prior express written permission.
#
# No license under any patent, copyright, trade secret or other intellectual property right is granted to or conferred upon you by disclosure or delivery of the Materials, either expressly, by implication, inducement, estoppel or otherwise. Any license under such intellectual property rights must be express and approved by Intel in writing.
#
# ./README.txt
#

#!/usr/bin/env python
"""
 BiosSwap.py

 ./README.txt

 For help information, use "python BiosSwap.py -h"

"""


from __future__ import print_function
import sys
import os
import multiprocessing
import argparse
from time import sleep
import struct

#
# For information on Flreg1, refer to the SPI Programmer's Guide.
#
class Flreg1:
    """FLREG1 Flash Region 1 (BIOS) Register"""
    # FRBA + 0x04
    # Bit 30:16
    RegionLimit = 0x0000
    # Bit 14:0
    RegionBase = 0x7FFF

    def __init__(self, FRBA, IFWI):
        openfileIfwi = open(IFWI, 'rb')
        print ("Parsing data at Flash Region Base Address: ", FRBA)
        openfileIfwi.seek(FRBA + 0x04, 0)
        self.RegionBase = openfileIfwi.read(2)
        self.RegionBase = struct.unpack("<H", self.RegionBase)[0]
        print ("Flreg1.RegionBase located: ", self.RegionBase)

        openfileIfwi.seek(FRBA + 0x06, 0)
        self.RegionLimit = openfileIfwi.read(2)
        self.RegionLimit = struct.unpack("<H", self.RegionLimit)[0]
        print ("Flreg1.RegionLimit located: ", self.RegionLimit)

        openfileIfwi.close()

#
# For information on Flmap0, refer to the SPI Programmer's Guide.
#
class Flmap0:
    """FLMAP0 Flash Map 0 Register"""
    # FDBAR + 0x14
    # Bit 23:16.  Multiply by 16 for the actual base address.
    # 1 Byte of Data at FDBAR + 0x16
    Frba = None

    def __init__(self, FDBAR, IFWI):
        print ("Parsing data at Flash Descriptor Base Address: ", FDBAR)
        openfileIfwi = open(IFWI, 'rb')
        openfileIfwi.seek(FDBAR + 0x16, 0)
        self.Frba = openfileIfwi.read(1)
        openfileIfwi.close()
        self.Frba = struct.unpack("<B", self.Frba)[0]
        print ("Flmap0.Frba located: ", self.Frba)


#
# For information on FlashDescriptorContent, refer to the SPI Programmer's Guide.
#
class FlashDescriptorContent:
    """Data structure of the Flash Descriptor"""
    # FDBAR is address 0x0 of the SPI flash device on chip select 0.
    FDBAR = None
    flmap0 = None
    flreg1 = None

    def __init__(self, IFWI):
        self.FDBAR = 0x0000
        print ("Parsing IFWI to initialize Flash Descriptor Content...")
        self.flmap0 = Flmap0(self.FDBAR, IFWI)
        self.flreg1 = Flreg1(self.flmap0.Frba * 16, IFWI)

class IFWI_Image:
    """Information about the IFWI binary file"""
    IFWI_SIZE = None
    BIOS_SIZE = None
    BIOS_START_ADDRESS = None
    BIOS_END_ADDRESS = None


    def __init__(self, IFWI):
        print("Begin analyzing IFWI file contents...")
        ifwi_descriptor = FlashDescriptorContent(IFWI)
        self.BIOS_SIZE = ((ifwi_descriptor.flreg1.RegionLimit*4096 + 0xFFF) - (ifwi_descriptor.flreg1.RegionBase * 4096) ) + 1
        self.BIOS_START_ADDRESS = (ifwi_descriptor.flreg1.RegionBase * 4096)
        fileinfo = os.stat(IFWI)
        self.IFWI_SIZE = fileinfo.st_size
        self.BIOS_END_ADDRESS = self.BIOS_START_ADDRESS + self.BIOS_SIZE
        print("End analyzing IFWI file contents.")
        print("  IFWI_SIZE: ", self.IFWI_SIZE)
        print("  BIOS_SIZE: ", self.BIOS_SIZE)
        print("  BIOS_START_ADDRESS: ", self.BIOS_START_ADDRESS)
        print("  BIOS_END_ADDRESS: ", self.BIOS_END_ADDRESS)
        # If an input IFWI file appears invalid, exit gracefully.
        if self.IFWI_SIZE <= 0 or self.BIOS_SIZE <= 0 or \
           self.IFWI_SIZE <= self.BIOS_SIZE or \
           self.BIOS_END_ADDRESS <= self.BIOS_START_ADDRESS or \
           self.IFWI_SIZE <= self.BIOS_START_ADDRESS or \
           self.IFWI_SIZE < self.BIOS_END_ADDRESS:
            print ("NOTICE: Unsupportable IFWI file.  Aborting process due to invalid input file.")
            sys.exit(1)

def _read_and_write_bytes (read_file, read_address_start, read_address_end, write_file):
    read_block_size = 1024

    for read_address in range(read_address_start, read_address_end, read_block_size):
      read_file.seek(read_address)
      bytes_remaining = read_address_end - read_address
      if read_address + read_block_size < read_address_end:
        write_file.write(read_file.read(read_block_size))
      else:
        write_file.write(read_file.read(bytes_remaining))


def extractBios(settings):
    """Extract BIOS binary from IFWI binary"""
    print ("Extract_BIOS process start:")
    BKC_IFWI = IFWI_Image(settings.IFWI)

    openfileIfwiTemplate = open(settings.IFWI, 'rb')
    outputfile = open(settings.output, 'wb')
    outputfile.truncate()

    # Copy the BIOS region of the IFWI byte-by-byte into the output BIOS file.
    _read_and_write_bytes(openfileIfwiTemplate, BKC_IFWI.BIOS_START_ADDRESS, BKC_IFWI.BIOS_END_ADDRESS, outputfile)

    # close the new BIOS image.
    outputfile.close()

def removeBios(settings):
    """Create IFWI binary file with BIOS removed."""
    print ("Remove_BIOS process start:")
    BKC_IFWI = IFWI_Image(settings.IFWI)

    openfileIfwiTemplate = open(settings.IFWI, 'rb')
    outputfile = open(settings.output, 'wb')
    outputfile.truncate()

    # Copy the BIOS region of the IFWI byte-by-byte into the output BIOS file.
    _read_and_write_bytes(openfileIfwiTemplate, 0, BKC_IFWI.BIOS_START_ADDRESS, outputfile)

    # close the new BIOS image.
    outputfile.close()


def mergeIfwi(settings):
    """IFWI-to-IFWI BIOS Image Transfer"""
    print ("Merge_IFWI proceedure start:")
    BKC_IFWI = IFWI_Image(settings.IFWI)
    External_IFWI = IFWI_Image(settings.BIOS)

    print ("BKC_IFWI BIOS Size, BIOS Start Address, IFWI size: ", BKC_IFWI.BIOS_SIZE, BKC_IFWI.BIOS_START_ADDRESS, BKC_IFWI.IFWI_SIZE)
    print ("External_IFWI BIOS Size, BIOS Start Address, IFWI size: ", External_IFWI.BIOS_SIZE, External_IFWI.BIOS_START_ADDRESS, External_IFWI.IFWI_SIZE)
    # If the two input IFWI file appears invalid, exit gracefully.
    if  BKC_IFWI.BIOS_SIZE != External_IFWI.BIOS_SIZE:
        print ("NOTICE: Input IFWI files have different BIOS sizes. Aborting merge IFWI attempt.")
        sys.exit(1)



    openfileIfwiTemplate = open(settings.IFWI, 'rb')
    openfileWorkaround = open(settings.BIOS, 'rb')

    outputfile = open(settings.output, 'wb')
    outputfile.truncate()

    # From the start of the IFWI until the start of the BIOS region, copy all bits exactly.
    _read_and_write_bytes(openfileIfwiTemplate, 0, BKC_IFWI.BIOS_START_ADDRESS, outputfile)

    # From the start of the BIOS region, copy in the External IFWI BIOS region instead.
    _read_and_write_bytes(openfileWorkaround, External_IFWI.BIOS_START_ADDRESS, External_IFWI.BIOS_END_ADDRESS, outputfile)

    # If the BIOS region was not the end of the IFWI image, continue copying all remaining bits exactly.
    _read_and_write_bytes(openfileIfwiTemplate, BKC_IFWI.BIOS_END_ADDRESS, BKC_IFWI.IFWI_SIZE, outputfile)

    # close the new IFWI image.
    outputfile.close()


def biosSwap(settings):
    """Transfer BIOS image into existing IFWI image"""
    print ("BIOS_Swap proceedure start:")

    BKC_IFWI = IFWI_Image(settings.IFWI)

    fileinfo = os.stat(settings.BIOS)
    BIOS_SIZE = fileinfo.st_size

    if  BKC_IFWI.BIOS_SIZE != BIOS_SIZE:
        print ("NOTICE: Input IFWI and Input BIOS have different BIOS sizes. Aborting BIOS swap attempt.")
        sys.exit(1)

    openfileIfwiTemplate = open(settings.IFWI, 'rb')
    openfileWorkaround = open(settings.BIOS, 'rb')

    outputfile = open(settings.output, 'wb')
    outputfile.truncate()


    # From the start of the IFWI until the start of the BIOS region, just copy all bits exactly.
    _read_and_write_bytes(openfileIfwiTemplate, 0, BKC_IFWI.BIOS_START_ADDRESS, outputfile)

    # Use BIOS file to replace the BIOS region in the IFWI.
    _read_and_write_bytes(openfileWorkaround, 0, BIOS_SIZE, outputfile)

    # If the BIOS region was not the end of the IFWI image, continue copying all remaining bits exactly.
    _read_and_write_bytes(openfileIfwiTemplate, BKC_IFWI.BIOS_END_ADDRESS, BKC_IFWI.IFWI_SIZE, outputfile)

    # close the new IFWI image.
    outputfile.close()


if __name__ == "__main__":

    if sys.version_info < (2, 6):
        sys.exit(1)


    parser = argparse.ArgumentParser()
    parser.add_argument("IFWI", help="(IN) Board IFWI binary file name. ")
    parser.add_argument("BIOS", help="(IN) BIOS binary, rom, or fv file name. Ignored if using -e.  Must be a valid IFWI binary if using -m.")
    parser.add_argument("output", help="(OUT) New Board IFWI binary file name. This file will be overwritten.")
    parser.add_argument("-e","--extract_BIOS", action="store_true", help="(IN) output file will only contain the BIOS region removed from the IFWI binary. Overrides -m")
    parser.add_argument("-m","--merge_IFWI", action="store_true", help="(IN) Merge an IFWI image with another IFWI image, instead of just a BIOS image. Requires BIOS option to be a valid IFWI binary")
    parser.add_argument("-r","--remove_BIOS", action="store_true", help="(IN) output file will only contain the IFWI region with BIOS removed.  Requires BIOS option to be a valid IFWI binary")
    args = parser.parse_args()


    try:
        if args.extract_BIOS:
            if args.merge_IFWI:
                print ("ERROR: BiosSwap arguments --merge_IFWI and --extract_BIOS cannot be used at the same time.")
                sys.exit(1)
            extractBios(args)
        elif args.merge_IFWI:
            mergeIfwi(args)
        elif args.remove_BIOS:
            removeBios(args)
        else:
            biosSwap(args)

    except KeyboardInterrupt:
        print ("BiosSwap execution aborted: Aborted through Keyboard Interrupt \"Ctrl-C\"")
        sys.exit(1)
    except:
        print ("BiosSwap execution aborted: Generic Exit Code")
        sys.exit(1)

    sys.exit(0)

