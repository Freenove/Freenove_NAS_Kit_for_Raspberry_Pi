############################################
Appendix II: Introduction to Main Components
############################################

This appendix introduces the main components of this case and their functions.

Introduction to Freenove PCIe to SATA for Raspberry Pi
******************************************************

In this tutorial, we refer to this component as the **PCIe to SATA Adapter**.


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_00.png
    :align: center
    :class: image-border

Here are its key features:


* **PCIe to SATA:** Converts one PCIe lane (supporting PCIe Gen 3.0) into five SATA 3.0 (6 Gbps) ports.

* **Power Supply:** Supports a wide DC input voltage range of 12–23 V. Its onboard high-efficiency voltage regulation circuits provide multiple power outputs (12 V/5 V/3.3 V), easily meeting the full-load power requirements of four HDDs and one M.2 SATA SSD.

* **MCU Control:** Features an independent onboard MCU for individual drive power control, power sequencing, and automatic temperature-controlled cooling. It also includes a Type-C DFU port for convenient future firmware updates.

* **Compatible Sizes:** Supports 2242 and 2280 M.2 SATA SSDs, which can be used as high-speed cache drives. :combo:`red font-bolder:Note: This slot supports only SATA SSDs (with B+M Key notches), not NVMe SSDs.`

:combo:`red font-bolder:Warning: The PCIe x4 gold-finger connector on the bottom of the board uses a custom pinout designed exclusively for this kit and is not compatible with the standard PCIe specification. This Adapter is intended for use only with the included SATA board. Never insert it into a PC motherboard, PCIe expansion dock, or any other standard PCIe slot, as this may cause severe hardware damage!`

PCIe IN
====================

Connects to the Raspberry Pi 5's native PCIe interface via the dedicated FPC cable and supports the PCIe Gen 3.0 protocol. According to the PCIe consortium, PCIe Gen 3.0 x1 supports speeds of up to 8 GT/s, equivalent to approximately 985 MB/s.

`https://en.wikipedia.org/wiki/PCI_Express#Comparison_table <https://en.wikipedia.org/wiki/PCI_Express>`_

Buzzer
====================

The buzzer uses different sounds to indicate the current system status:


* **Key Press:** A short beep (100 ms) indicates that the button press has been registered successfully.

* **Power ON:** Three ascending tones, [Do] → [Re] → [Mi] (800 ms), indicate that the system voltage self-check is complete and the Raspberry Pi is starting up.

* **HDD Power ON:** A power-up sequence notification consisting of six short beeps (50 ms each, with a default interval of 1000 ms), followed by one long beep (400 ms), indicates that all hard drives have been powered on sequentially.

* **Power OFF:** Three descending tones, [Mi] → [Re] → [Do] (800 ms), indicate that the system is shutting down and all power outputs are being turned off.

* **Voltage Error:** Repeated rapid beeps, [Beep]-[Beep]-[Beep]..., indicate abnormal system voltage. **Disconnect the power supply immediately!**

Introduction to Freenove SATA Board for Raspberry Pi
****************************************************

In this tutorial, we refer to this component as the **SATA Board**.


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_02.png
    :align: center
    :class: image-border

Here are its key features:


* **Drive Interface:** 4 × SATA 22-pin connectors (7 + 15 pins, data + power)

* **Supported Protocol:** SATA 3.0 (6 Gbps)

* **Power Supply:** 12 V/5 V, up to 6 A (maximum)

Introduction to Freenove GPIO Board for Raspberry Pi
****************************************************


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_03.png
    :align: center
    :class: image-border

The GPIO Board extends all GPIO pins of the Raspberry Pi 5 to the exterior of the case, significantly simplifying the connection and debugging of external devices. The onboard I2C connector also brings out the Raspberry Pi's I2C bus for communication with the MCU on the PCIe to SATA Adapter. This allows the Raspberry Pi to collect real-time system operating data and intelligently control cooling and power management.

Introduction to Freenove Power Board for Raspberry Pi
*****************************************************

In this tutorial, we refer to this component as the **Power Board**.


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_05.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_07.png
    :align: center
    :class: image-border

The Power Board is specially designed for the Raspberry Pi 5. It uses a standard DC connector as the power input for the entire NAS system, providing stable power to all components. Its onboard high-efficiency buck converter provides a dedicated power supply of up to 6 A for the Raspberry Pi 5, meeting the system's power demands under full-load read/write conditions. It also brings the HDMI ports and SD card slot to the same side as the DC power connector for neat rear cable routing and easier access. The drive activity indicators are also brought to the outer side of the case, allowing you to monitor each hard drive's status in real time.

SD Card Slot
====================

This interface extends the Raspberry Pi 5's SD card slot to the case interface area, allowing all ports to be arranged on the same side. The design strictly complies with the SDR104 transmission protocol, ensuring full compatibility with official Raspberry Pi SD cards and supporting bus speeds of up to 104 MB/s.

`https://www.raspberrypi.com/documentation/accessories/sd-cards.html#content <https://www.raspberrypi.com/documentation/accessories/sd-cards.html>`_

https://www.sdcard.org/developers/sd-standard-overview/bus-speed-default-speed-high-speed-uhs-sd-express/

Introduction to Raspberry Pi 5 (RPi 5)
**************************************

At the time of writing, this product supports only the Raspberry Pi 5. The following images show the physical appearance and model diagram of the Raspberry Pi 5.


.. list-table::
    :align: center
    :class: table-line

    * - Raspberry Pi 5 (Physical View)
      - Raspberry Pi 5 (Model Diagram)

    * - |img235|
      - |img236|


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_10.png
    :align: center
    :class: image-border

GPIO
====================

GPIO stands for General-Purpose Input/Output. We will introduce the specific functions of the Raspberry Pi's pins and how you can use them in various ways in your projects. Most RPi module pins can be used as either inputs or outputs, depending on your program and its functions. When programming the GPIO pins, there are three different ways to reference them: GPIO numbering, physical numbering, and WiringPi GPIO numbering.

BCM GPIO Numbering
====================

The Raspberry Pi CPU uses Broadcom (BCM) processors, including the BCM2835, BCM2836, and BCM2837. GPIO pin numbers are assigned by the processor manufacturer and are used by the computer to identify each pin. The pin numbers themselves have no particular meaning; they are simply used for identification. Since their numeric values do not follow the physical pin layout or any specific order, they are difficult to memorize. Therefore, you will need a printed reference or a reference board that fits over the pins.

Each pin is defined as shown below:


.. image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_13.png
    :align: center
    :class: image-border

For more details about GPIO pin definitions, please refer to https://pinout.xyz/

Power requirements for different versions of the Raspberry Pi are shown in the following table:


.. role:: rowmark
   :class: row-mark

.. list-table::
    :align: center
    :class: zebra
    :widths: 2 1 2 1
    :header-rows: 1

    * - Product
      - Recommended PSU current capacity
      - Maximum total USB peripheral current draw
      - Typical bare-board active current consumption

    * - Raspberry Pi Model A
      - 700mA
      - 500mA
      - 200mA

    * - Raspberry Pi Model B
      - 1.2A
      - 500mA
      - 500mA

    * - Raspberry Pi Model A+
      - 700mA
      - 500mA
      - 180mA

    * - Raspberry Pi Model B+
      - 1.8A
      - 600mA/1.2A (switchable)
      - 330mA

    * - Raspberry Pi 2 Model B
      - 1.8A
      - 600mA/1.2A (switchable)
      - 350mA

    * - Raspberry Pi 3 Model B
      - 2.5A
      - 1.2A
      - 400mA

    * - Raspberry Pi 3 Model A+
      - 2.5A
      - Limited by PSU, board, and connector ratings only.
      - 350mA

    * - Raspberry Pi 3 Model B+
      - 2.5A
      - 1.2A
      - 500mA

    * - Raspberry Pi 4 Model B
      - 3.0A
      - 1.2A
      - 600mA

    * - :rowmark:`Raspberry Pi 5 Model B`
      - 5.0A
      - 1.6A (600mA if using a 3A power supply)
      - 800mA

    * - Raspberry Pi Zero W
      - 1.2A
      - Limited by PSU, board, and connector ratings only.
      - 150mA

    * - Raspberry Pi Zero
      - 1.2A
      - Limited by PSU, board, and connector ratings only
      - 100mA

For more details, please refer to:

`https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply <https://www.raspberrypi.com/documentation/computers/raspberry-pi.html>`_


.. |img235| image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_08.png
.. |img236| image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_09.png
   :width: 62%
   :class: no-scaled-link
