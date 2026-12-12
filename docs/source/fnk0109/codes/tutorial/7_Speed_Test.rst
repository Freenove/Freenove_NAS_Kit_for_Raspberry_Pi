####################
Chapter 7 Speed Test
####################

This chapter is optional and is intended for users who want to test the read and write speeds of their Disk and SD cards.

7.1 SD Card Speed Test
**********************

Raspberry Pi official microSD cards support DDR50 and SDR104 bus speeds, with a maximum transfer rate of up to 104 MB/s.

`https://www.raspberrypi.com/documentation/accessories/sd-cards.html#content <https://www.raspberrypi.com/documentation/accessories/sd-cards.html>`_

https://www.sdcard.org/developers/sd-standard-overview/bus-speed-default-speed-high-speed-uhs-sd-express/

Open a terminal and run the following command:


.. code-block:: console

    git clone https://github.com/TheRemote/PiBenchmarks


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_00.png
    :align: center
    :class: image-border

Enter the directory:


.. code-block:: console

    cd PiBenchmarks/

Grant the script executable permission:


.. code-block:: console

    chmod +x Storage.sh


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_01.png
    :align: center
    :class: image-border

Start the speed test. Note that the first run will download the required dependencies, so it may take some time to complete.


.. code-block:: console

    sudo ./Storage.sh ~/


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_02.png
    :align: center
    :class: image-border

After the speed test is complete, follow the prompts to enter a description and an alias for your SD card (any characters can be used).


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_03.png
    :align: center
    :class: image-border

Test Results:


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_04.png
    :align: center
    :class: image-border

7.2 Disk Device Speed Test
**************************

The Raspberry Pi 5 has a PCIe x1 slot certified for PCIe Gen 2.0, with a theoretical maximum throughput of 5 GT/s, equivalent to approximately 500 MB/s for read and write operations. Although the slot is not officially certified for PCIe Gen 3.0, it can be forced to operate in Gen 3.0 mode for potentially higher speeds.

The PCIe consortium states that PCIe Gen 3.0 x1 supports speeds of up to 8 GT/s, equivalent to approximately 985 MB/s.

`https://en.wikipedia.org/wiki/PCI_Express#Comparison_table <https://en.wikipedia.org/wiki/PCI_Express>`_

`https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#pcie-gen-3-0 <https://www.raspberrypi.com/documentation/computers/raspberry-pi.html>`_

According to the SATA 3.0 specification, the interface bandwidth is 6 Gbps, equivalent to a theoretical effective bandwidth of approximately 600 MB/s.

`https://en.wikipedia.org/wiki/SATA_Express#Features <https://en.wikipedia.org/wiki/SATA_Express>`_

7.2.1 Mounting Disk Devices
===========================

Disk mounting methods vary between NAS operating systems. (For other systems, please refer to the relevant documentation.) Sections 4.2.2 and 5.1.2 describe disk formatting and mounting in OMV and fnOS, respectively.

Open a terminal and run the following command to view all detected disk devices and their mount points:


.. code-block:: console

    lsblk


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_05.png
    :align: center
    :class: image-border

As shown above, the Raspberry Pi 5 has successfully detected multiple disk devices. mmcblk0p1 is the system drive, sda is a 3.5-inch HDD, and sdd is a SATA SSD. sda1 and sdd1 indicate that the partitions on these two drives have been successfully mounted and are ready for data storage.

7.2.2 Speed Test
====================

After mounting all disk devices, run the following command to enter the PiBenchmarks directory. We will then test each device individually.


.. code-block:: console

    cd PiBenchmarks/


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_06.png
    :align: center
    :class: image-border

Run the following command to test the HDD. (Note: Replace the ``/srv/dev...`` path in the command with the actual mount point you found in Section 7.2.1.)


.. code-block:: console

    sudo ./Storage.sh /srv/dev-disk-by-uuid-dbfb573d-9f9a-4353-972d-8e1241ff9ce1


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_07.png
    :align: center
    :class: image-border

After the speed test is complete, follow the prompts to enter a description and an alias for your disk (any characters can be used).


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_08.png
    :align: center
    :class: image-border

Test Results:


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_09.png
    :align: center
    :class: image-border

Next, run the following command to test the SATA SSD. (Note: Replace the ``/srv/dev...`` path in the command with the actual mount point you found in Section 7.2.1.)


.. code-block:: console

    sudo ./Storage.sh /srv/dev-disk-by-uuid-3c594d89-7018-4bc8-97c1-e1c88b96bd01/


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_10.png
    :align: center
    :class: image-border

The test results are shown below. The Raspberry Pi 5 uses a single-lane PCIe 2.0 bus by default, with a theoretical physical bandwidth of 500 MB/s. The actual speed may be lower, so the measured speed has already reached the performance limit of the Raspberry Pi 5's default bus. Due to this bus limitation, the SATA 3.0 maximum speed cannot be fully achieved. This is normal.


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_11.png
    :align: center
    :class: image-border

Performance varies between disks, and individual test results may have some margin of error. This is normal.

7.2.3 PCIe Gen 3.0 Speed Test
=============================

As mentioned in the preface, the Raspberry Pi's PCIe Gen 3.0 has not been officially certified. Although functional, its performance may not be as reliable as desired.

This section is exploratory. Since the PCIe to SATA Adapter natively supports the PCIe 3.0 protocol, we retested the HDD (sda) and SATA SSD (sdd) with PCIe Gen 3.0 enabled to measure their actual performance under extreme load.

Enable PCIe Gen 3.0
--------------------

Add ``dtparam=pciex1`` and ``dtparam=pciex1_gen=3`` to /boot/firmware/config.txt to enable PCIe Gen 3.0.

Open the file by running the following command:


.. code-block:: console

    sudo nano /boot/firmware/config.txt

Add ``dtparam=pciex1`` and ``dtparam=pciex1_gen=3`` at the end of the file, as shown below.


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_12.png
    :align: center
    :class: image-border

Press Ctrl+O to save the file, Enter to confirm, and Ctrl+X to exit.

Reboot your Raspberry Pi:


.. code-block:: console

    sudo reboot

After rebooting, run the speed tests again.


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_13.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/7_Speed_Test/7_Speed_Test_14.png
    :align: center
    :class: image-border

The test results are shown above (HDD (sda) on the left and SATA SSD (sdd) on the right). Due to its physical limitations, the HDD is unaffected by the change in PCIe bus protocol. However, the SATA SSD shows a significant performance improvement, reaching the physical performance limit of SATA 3.0 (6 Gbps) in real-world applications.

If you use an M.2 SATA SSD as a cache drive or frequently perform simultaneous high-load read/write operations across multiple drives, enabling PCIe Gen 3.0 is recommended for its higher bus bandwidth.

Disable PCIe Gen 3.0
--------------------

Remove the lines added in the previous step to disable PCIe Gen 3.0.

Delete ``dtparam=pciex1`` and ``dtparam=pciex1_gen=3`` from /boot/firmware/config.txt.

After removing these lines, the bus will revert to PCIe Gen 2.0.
