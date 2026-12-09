#####################################
1 Flashing OS to SD Card or USB Drive
#####################################

This tutorial explains how to flash Raspberry Pi OS onto an SD card or USB drive with a capacity of at least 16 GB. If you already have an SD card or USB drive that can boot your Raspberry Pi, you can skip this section.

1.1 Component List
********************


.. table::
    :align: center
    :class: table-line
    :widths: grid

    +-----------------------------------------------------------------------------------------------+-----------------------------------------------------------------------------------------------+
    | Raspberry Pi 5 x 1                                                                            | 27W Power Adapter x 1                                                                         |
    |                                                                                               | (:red:`or a power adapter compatible with Raspberry Pi official one that can output 5.1V/5A`) |
    | |img5|                                                                                        |                                                                                               |
    |                                                                                               | |img6|                                                                                        |
    +-----------------------------------------------------------------------------------------------+-----------------------------------------------------------------------------------------------+
    | Micro SD Card (TF Card) x1, Card Reader x1                                                                                                                                                    |
    |                                                                                                                                                                                               |
    | |img7|                                                                                                                                                                                        |
    +-----------------------------------------------------------------------------------------------+-----------------------------------------------------------------------------------------------+

1.2 Raspberry Pi OS
********************

**Without a Screen - Use Raspberry Pi - under Windows PC**

.. raw:: html

    <iframe style="display: block; margin: 0 auto;" height="421.875" width="750" src="https://www.youtube.com/embed/XpiT_ezb_7c" frameborder="0" allowfullscreen></iframe>

Different NAS setups require different installation methods:


* Method 1 (Official OS + Script-Based Deployment): Suitable for systems such as **OMV, CasaOS, and Nextcloud**. Select and install the official Raspberry Pi OS using the flashing tool (Raspberry Pi OS Lite (64-bit) is recommended). After the first boot and network connection, run the corresponding one-click installation script to complete the deployment. Click here for the complete instructions.

* Method 2 (Custom System Image): Suitable for standalone systems such as **fnOS and DietPi**. There is no need to install the official Raspberry Pi OS first. Simply download the prebuilt system image (such as .img or .xz) from the corresponding official website, then select Use Custom in the flashing tool to flash it directly. Click here for the complete instructions.

1.2.1 Official OS + Script-Based Deployment
===========================================

Choose Raspberry Pi Device
--------------------------

First, put your Micro **SD card** into card reader and connect it to USB port of PC.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_01.png
    :align: center
    :class: image-border

Open Raspberry Pi Imager.

Select **Raspberry Pi 5** under Device, and then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_02.png
    :align: center

Choose Operating System
-----------------------

Click OS, scroll down and select **Raspberry Pi OS (other)**, then choose **Raspberry Pi OS Lite (64-bit)**. Click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_03.png
    :align: center

Choose Storage Devide
---------------------

Select the SD card and click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_04.png
    :align: center

Customisation
--------------------

Step 1: Enter the hostname (the default is raspberrypi), then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_05.png
    :align: center

Step 2: Select your location, time zone and keyboard layout. Then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_06.png
    :align: center

Step 3: Enter your username and password. Re-enter the password to confirm it. The default username is **pi**, and the default password is **raspberry**. Then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_07.png
    :align: center

Step 4: Enter the SSID and password of your wireless network. Re-enter the password to confirm it. Then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_08.png
    :align: center

Step 5: Enable SSH to allow remote access, then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_09.png
    :align: center

Step 6: Click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_10.png
    :align: center

Writing System to Micro SD Card
-------------------------------

After finishing customisation configuration, the interface will show all the configuration you have made. Click WRITE to write the OS to your SD card after confirming everything is correct.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_11.png
    :align: center

:red:`Warning: Before starting the write process, ensure you have backed up all data on the storage device. This operation will permanently erase all data on the device. If you have completed the backup, click` :combo:`red font-bolder:I UNDERSTAND, ERASE AND WRITE` :red:`to continue.`


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_12.png
    :align: center

Wait for the writing and verification process to complete.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_13.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_14.png
    :align: center
    :class: image-border

Done
--------------------

Congratulations! Raspberry Pi OS has been successfully flashed to the SD card, and all your custom settings have been applied. Click FINISH to complete the process.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_15.png
    :align: center

1.2.2 Custom System Image
=========================

Download the system image from the corresponding official website. In the following example, we will use fnOS to demonstrate how to flash a custom system image onto an SD card.

Click the link below to download the fnOS custom system image: https://fnnas.com/download-arm


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_16.png
    :align: center
    :class: image-border

Choose Raspberry Pi Device
--------------------------

First, put your Micro **SD card** into card reader and connect it to USB port of PC.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_01.png
    :align: center
    :class: image-border

Open Raspberry Pi Imager.

Select **Raspberry Pi 5** under Device, and then click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_02.png
    :align: center

Choose Operating System
-----------------------

Click OS, scroll down and select **Use Custom**, then choose the downloaded fnOS system image file. Click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_17.png
    :align: center


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_18.png
    :align: center

Choose Storage Devide
---------------------

Select the SD card and click NEXT.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_04.png
    :align: center

Writing System to Micro SD Card
-------------------------------

After finishing customisation configuration, the interface will show all the configuration you have made. Click WRITE to write the OS to your SD card after confirming everything is correct.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_19.png
    :align: center

:red:`Warning: Before starting the write process, ensure you have backed up all data on the storage device. This operation will permanently erase all data on the device. If you have completed the backup, click` :combo:`red font-bolder:I UNDERSTAND, ERASE AND WRITE` :red:`to continue.`


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_20.png
    :align: center

Wait for the writing and verification process to complete.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_21.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_22.png
    :align: center
    :class: image-border

Done
--------------------

Congratulations! The custom system image has been successfully flashed to the SD card, and all your custom settings have been applied. Click FINISH to complete the process.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_23.png
    :align: center

1.3 Remote Desktop
********************

If you don't have a spare display, mouse, or keyboard for your RPi, you can use a remote desktop to share your PC's display, keyboard, and mouse with the RPi. The following section explains how to set it up:

:ref:`MAC OS remote desktop <fnk0109/codes/tutorial/1_flashing_os_to_sd_card_or_usb_drive:mac os remote desktop>` and :ref:`Windows OS remote desktop <fnk0109/codes/tutorial/1_flashing_os_to_sd_card_or_usb_drive:windows os remote desktop>`.

Mac OS Remote Desktop
=====================

Open Terminal and enter the following command.

If you specified a custom hostname when flashing the OS, replace raspberrypi with your hostname.

:combo:`red font-bolder:If this command doesn’t work, please move to next page.`

.. code-block:: console

    ssh pi@raspberrypi.local

The default password is **raspberry** (case-sensitive).


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_24.png
    :align: center

You may be prompted to type **yes** during the connection process.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_25.png
    :align: center

You can also use the IP address to log in to your Pi.

Log in to your **router** and find the **IP address** assigned to the device named "raspberry pi". For example, I found that **my RPi's IP address is "192.168.1.131".**

Open Terminal and enter the following command.

.. code-block:: console

    ssh pi@192.168.1.131

When the prompt **pi@raspberrypi**:~ $ appears, you have successfully logged in to your Raspberry Pi. You can then skip to the next section.


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_26.png
    :align: center

Windows OS Remote Desktop
=========================

**If you are using Windows 10, you can use the following method to log in to your Raspberry Pi without a desktop environment.**

Press **Win + R**, enter **cmd**, and click OK. Then enter the following command to check the IP address:

.. code-block:: console

    ping -4 raspberrypi.local


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_27.png
    :align: center
    :class: image-border

In this example, 192.168.1.147 is the IP address of my Raspberry Pi.

Alternatively, log in to your **router** and find the **IP address** assigned to the device named **"raspberrypi"**. For example, **my Raspberry Pi's IP address is 192.168.1.147.**

.. code-block:: console

    ssh pi@xxxxxxxxxxx(IP address)

Enter the following command:

.. code-block:: console

    ssh pi@192.168.1.147


.. image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_28.png
    :align: center
    :class: image-border


.. |img5| image:: ../_static/imgs/Appendix_II_Introduction_to_Main_Components/Appendix_II_Introduction_to_Main_Components_08.png
   :width: 81%
   :class: no-scaled-link
.. |img6| image:: ../_static/imgs/1_Flashing_OS_to_SD_Card_or_USB_Drive/1_Flashing_OS_to_SD_Card_or_USB_Drive_00.png
   :width: 58%
   :class: no-scaled-link
.. |img7| image:: ../_static/imgs/Appendix_I_Parts_List/Appendix_I_Parts_List_36.png
   :width: 42%
   :class: no-scaled-link
