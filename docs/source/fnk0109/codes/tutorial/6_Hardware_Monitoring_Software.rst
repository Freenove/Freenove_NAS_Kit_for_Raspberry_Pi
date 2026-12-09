######################################
Chapter 6 Hardware Monitoring Software
######################################

6.1 Installing the Hardware Monitoring Software
***********************************************

6.1.1 Enabling I2C (Important)
==============================

I2C must be enabled because it is required for communication between the Raspberry Pi 5 and the PCIe to SATA Adapter. If this feature is not enabled, the software will not run. The steps for enabling I2C vary between NAS operating systems. (For other systems, please refer to the relevant documentation.) This section covers only the procedures for OMV and fnOS.

:combo:`red font-bolder:Note: In the latest Raspberry Pi OS 13 (Trixie), passwordless sudo is officially disabled. You will need to enter your user password whenever you run a sudo command. Please enter your password when prompted. (Note: The default password is "raspberry". Replace it with your own password if you have changed it.)`

Enabling I2C on OMV
--------------------

Run the following command to open the Raspberry Pi configuration interface:


.. code-block:: console

    sudo raspi-config

Navigate to Interface Options and press Enter.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_00.png
    :align: center
    :class: image-border

Select I2C and press Enter to enable it.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_01.png
    :align: center
    :class: image-border

Select Yes and press Enter.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_02.png
    :align: center
    :class: image-border

Select Finish to save the changes and exit the configuration interface.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_03.png
    :align: center
    :class: image-border

Enabling I2C on fnOS
--------------------

Run the following command to open the config.txt configuration file:


.. code-block:: console

    sudo nano /boot/firmware/config.txt


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_04.png
    :align: center
    :class: image-border

Add the following two lines at the end of the file, each on a new line: ``dtparam=i2c_arm=on`` and ``dtparam=i2c_vc=on``. After adding them, press Ctrl+X, then Y to save, and finally press Enter to exit.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_05.png
    :align: center
    :class: image-border

Run the following command to open the module configuration file:


.. code-block:: console

    sudo nano /etc/modules


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_06.png
    :align: center
    :class: image-border

Add the following line on a new line at the end of the file: ``i2c-dev``. After adding it, press Ctrl+X, then press Y to confirm saving, and finally press Enter to exit.

Run ``sudo reboot`` to restart the Raspberry Pi and apply the I2C configuration changes.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_07.png
    :align: center
    :class: image-border

6.1.2 Downloading the Code
==========================

Run the following commands in order to clone and download the code:


.. code-block:: console

    cd ~
    git clone https://github.com/Freenove/Freenove_NAS_Kit_for_Raspberry_Pi.git


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_08.png
    :align: center
    :class: image-border

6.1.3 Background Monitoring and Web Monitoring Services
=======================================================

Run the following commands in order to set up the background monitoring service:


.. code-block:: console

    cd Freenove_NAS_Kit_for_Raspberry_Pi/
    sudo python3 setup_expansion.py


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_09.png
    :align: center
    :class: image-border

Once the background service starts, the system automatically generates operation logs in the "Code/Logs/" directory, organized by date and hour. System hardware information is recorded once per minute. Run the following commands in order to view the available log files (replace the date with the one you want to check):


.. code-block:: console

    ls Code/Logs/
    ls Code/Logs/2026.09.21/


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_10.png
    :align: center
    :class: image-border

Run the following command to set up the web monitoring service:


.. code-block:: console

    sudo python3 setup_web.py


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_11.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_12.png
    :align: center
    :class: image-border

Once the setup is complete, open a browser on a computer connected to the same local network and visit the following address to access the system status monitoring page (:red:`replace <IP ADDRESS> with your Raspberry Pi's IP address`):

.. code-block:: console

    http://<IP ADDRESS>:8088/monitor


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_13.png
    :align: center
    :class: image-border

6.2 Hardware Configuration
**************************

6.2.1 Dashboard Monitoring
==========================

The dashboard monitors key hardware metrics in real time, showing the device's operating status.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_14.png
    :align: center
    :class: image-border

The following explains the parameters displayed:


* **Core Metrics:**

  * **CPU TEMP:** The internal temperature of the Raspberry Pi 5's SoC (System on Chip).

  * **Case TEMP:** The temperature inside the case, measured by the temperature sensor on the PCIe to SATA Adapter.

  * **MAX HDD TEMP:** The highest real-time temperature among all connected hard drives.

  * **FAN SPEED:** The fan's current real-time speed.

  * **FAN DUTY:** The fan's current PWM duty cycle.

  * **HDD0–HDD3/SATA SSD:** Real-time temperature of each drive (the system drive letter is shown in parentheses; "\-\-" indicates an empty slot).

* **Information and Control Panels:**

  * **Firmware Information:** Displays the I2C address, brand, firmware version, and last log time.

  * **Cooling System:** Displays the fan mode, auto temp range, fan speed, etc.

  * **Power Control System:** Displays core 1.25V voltage, drive power status, power-on delay, etc.

6.2.2 Cooling System Setting
============================

This interface allows you to manage the cooling system. Its appearance changes according to the selected mode: Auto, Manual, or Close.


.. list-table::
    :align: center
    :class: table-line

    * - Auto Mode

    * - |img157|

    * - Manual Mode

    * - |img158|

    * - Close

    * - |img159|

Auto Mode
--------------------

In Auto mode, the PCIe to SATA Adapter periodically reads its sensor temperature and compares it with the highest hard drive temperature reported by the Raspberry Pi. The higher value is used for fan speed control.

The fan speed curve and state machine control logic are shown in the line chart below:


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_18.png
    :align: center
    :class: image-border


* **Minimum Stall Protection (< T0):** Below T0, the fan runs at preset minimum duty to prevent stalling.

* **Fixed-Speed Cruise (T0–T1):** Between T0 and T1, the fan runs at a fixed low speed for basic cooling.

* **Linear Ramp Stage (T1–T4):** Between T1 and T4, the fan duty cycle increases smoothly and linearly across the T1–T2, T2–T3, and T3–T4 intervals.

* **Enhanced Cooling Stage (T4–T5):** Between T4 and T5, the fan maintains the preset high duty cycle to keep temperatures stable.

* **Overheat Protection (≥ T5):** At T5, the fan switches to the preset maximum duty cycle and runs at full speed to prevent overheating.

* **Schmitt Hysteresis:** As the temperature drops, fan speed decreases only when it falls below the current threshold minus the Schmitt Threshold, preventing frequent speed changes and noise near thresholds.

You can drag the blue control nodes (T0–T5) on the chart or enter precise values in the table on the right. Three quick presets are available at the top: **Quiet** prioritizes low fan noise for everyday idle operation; **Balanced** balances cooling performance and noise; **Performance** provides stronger airflow for high-load read/write operations.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_19.png
    :align: center
    :class: image-border

To change the Schmitt Value or PWM Frequency, enter the desired values in the fields on the left and click "Apply" in the lower-right corner. To retain the settings after a power loss or restart, check "Save to MCU Flash" in the lower-left corner before clicking "Apply". (The checkbox will clear automatically once the settings are saved to the MCU.)


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_20.png
    :align: center
    :class: image-border

Manual Mode
--------------------

In Manual mode, drag the blue control nodes on the chart or enter values in the table on the right, then click "Apply". To retain the settings after a power loss or restart, check "Save to MCU Flash" in the lower-left corner before clicking "Apply". (The checkbox will clear automatically once the settings are saved to the MCU.)


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_21.png
    :align: center
    :class: image-border

6.2.3 Power Control System Setting
==================================

This interface allows you to manage the power control system.


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_22.png
    :align: center
    :class: image-border

Enable **HDD Temp Auto Sync** to automatically synchronize the highest temperature among all connected hard drives to the MCU for coordinated fan speed control.

Adjust **HDD On Delay (ms)** to stagger the power-on sequence of the hard drives. This helps prevent voltage drops and drive disconnections caused by multiple drives starting simultaneously. To retain the settings after a power loss or restart, check "Save to MCU Flash" in the lower-left corner before clicking "Apply". (The checkbox will clear automatically once the settings are saved to the MCU.)


.. image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_23.png
    :align: center
    :class: image-border

:combo:`red font-bolder:Note: To turn off the power to a specific drive channel, edit the expansion_config.json file in the Freenove_NAS_Kit_for_Raspberry_Pi/Code directory. Before doing so, make sure the target drive has been safely unmounted and is idle to prevent data corruption. To ensure normal system boot, the power switch will automatically return to the ON state after a power-off and restart.`


.. |img157| image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_15.png
   :width: 60%
   :class: no-scaled-link
.. |img158| image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_16.png
   :width: 60%
   :class: no-scaled-link
.. |img159| image:: ../_static/imgs/6_Hardware_Monitoring_Software/6_Hardware_Monitoring_Software_17.png
   :width: 60%
   :class: no-scaled-link
