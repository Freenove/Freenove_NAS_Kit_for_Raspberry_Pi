##########################
Installing Raspberry Pi OS
##########################

After the assembly is complete, we will start installing the system for the Raspberry Pi. Regardless of whether you want to install the system on the NVMe SSD or not, you need to install the system on an SD card or USB flash drive first.

Analysis
********************


1. First of all, make sure you can enter the Raspberry Pi OS via SD card or U drive.

2. After booting the Raspberry Pi, you can use it to flash the OS image directly onto the NVMe SSD. Alternatively, you can purchase an NVMe SSD to USB adapter and flash the image using USB on Windows or macOS, much like you would for an SD card or USB drive.

3. With this analysis in mind, we can systematically carry out the necessary steps.

Raspberry Pi models manufactured at different times might not boot up in the same way as described, but that's okay; just follow our guide to proceed.

There are several ways to flash Raspberry Pi OS onto an SSD, each requiring different hardware tools.


.. list-table::
    :align: center
    :class: table-line num-1
    :widths: 1 8 5

    * - Ways
      - Ways of Flashing
      - Requirements

    * - 1
      - Use Raspberry Pi to flash the OS. This requires that you can successfully boot up the Raspberry Pi via SD card or U disk. (**Recommended, described in this tutorial**)
      - An SD card or a U disk that can access the Raspberry Pi OS.

    * - 2
      - Purchase an NVMe SSD to USB adapter and flash the image just like you would with an SD card or USB drive.
      - NVME SSD to USB adapter (need to be bought separately)

    * - 3
      - If there are spare M.2 NVME interface on the motherboard of your PC, you can insert the SSD to it to flash the OS.
      - PC with M.2 NVME interface

Caution: Incompatible SSDs
**************************

The recognition and read/write operations of the NVMe SSD are handled by the drivers of the Raspberry Pi 5. If you find that your SSD cannot be recognized by Pi 5 or is not readable/writable, please try to find a driver suitable for your SSD and install it on the Raspberry Pi, or replace the SSD, or purchase the adapter kit that comes with the SSD.
