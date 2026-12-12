##################################################
Chapter 4 Installing OpenMediaVault NAS (Optional)
##################################################

Cautions
********************


* **Project Copyright:** This project is originally developed by OpenMediaVault. Freenove has adapted it as a NAS solution for the Raspberry Pi. The project is licensed under the GNU General Public License v3.0 (GPL-3.0).

* **Supported Protocols:** The system supports various protocols, including SSH, FTP/SFTP, SMB/CIFS, and rsync.

* **Pricing:** openmediavault is currently free to use. However, we cannot guarantee that it will remain free in the future.

* **Seeking Help:** If you encounter any issues after carefully following this tutorial, please do not hesitate to contact our support team at `support@freenove.com <mailto:support@freenove.com>`_.

* **Important Note:** This project's API and user interface depend entirely on openmediavault. If OpenMediaVault discontinues these components, we will also remove the corresponding documentation, tutorials, and code.

Disclaimer
********************

Openmediavault is an open-source NAS (Network Attached Storage) solution available at:

https://github.com/openmediavault/openmediavault

We have adapted it solely for educational purposes and NAS functionality testing, with no commercial promotion or application intended. This tutorial is provided as supplementary learning material for enthusiasts.

Important Notes:


1. Since this project is based on a third-party open-source platform, please submit any technical issues encountered during setup to the original project's GitHub repository:

   https://github.com/openmediavault/openmediavault/issues

2. For advanced features such as plugins, RAID configurations, and Docker integration, please refer to the official OpenMediaVault forum:

   https://forum.openmediavault.org/

**If you have any questions, please feel free to contact us at** `support@freenove.com <mailto:support@freenove.com>`_

4.1 Installing OpenMediaVault
*****************************

In this guide, we will walk you through setting up a Raspberry Pi-based NAS. This involves installing the openmediavault software on your Raspberry Pi and configuring it accordingly. **For optimal stability and performance, a wired Ethernet connection is highly recommended**.

Flashing Raspberry Pi OS
========================

As mentioned in the openmediavault introduction, the system must be installed in an environment without a graphical user interface (GUI). Therefore, please first install a fresh version of Raspberry Pi OS Lite (64-bit) on your SD card or USB drive.

:combo:`red font-bolder:Note: If you have not yet flashed the Raspberry Pi OS Lite (64-bit) image, please refer to Section 1.2.1 (Official OS + Script-Based Deployment) in the "`:ref:`Installing Raspberry Pi OS.pdf <fnk0109/codes/tutorial/installing_raspberry_pi_os:installing raspberry pi os>`:combo:`red font-bolder:" document in the same directory.`

4.1.1 Installing openmediavault
===============================

Run the following two commands separately to update the system software packages:


.. code-block:: console

    sudo apt update
    sudo apt upgrade


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_00.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_01.png
    :align: center
    :class: image-border

Install wget by running the following command:


.. code-block:: console

    sudo apt install wget


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_02.png
    :align: center
    :class: image-border

Before installing openmediavault, please run the following pre-installation script to set up a persistent Ethernet connection and avoid subsequent connectivity issues. After the script finishes, restart the Raspberry Pi using ``sudo reboot``.


.. code-block:: console

    wget -O - https://raw.githubusercontent.com/OpenMediaVault-Plugin-Developers/installScript/master/preinstall | sudo bash


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_03.png
    :align: center
    :class: image-border

After rebooting, reconnect to the Raspberry Pi via SSH using ``ssh pi@[IP address]``, then run the following command to download and execute the openmediavault installation script.

Since a large number of dependency packages need to be installed, the process may take 10 to 30 minutes.

After the installation is complete, the Raspberry Pi will reboot automatically. If it does not reboot automatically, run ``sudo reboot`` to restart it manually.


.. code-block:: console

    wget -O - https://raw.githubusercontent.com/OpenMediaVault-Plugin-Developers/installScript/master/install | sudo bash


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_04.png
    :align: center
    :class: image-border

As shown below, openmediavault has been installed successfully.

After rebooting, the Raspberry Pi's IP address may change. You can refer to Section 1.3 in the ":ref:`Installing Raspberry Pi OS.pdf <fnk0109/codes/tutorial/installing_raspberry_pi_os:installing raspberry pi os>`" to check its current IP address.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_05.png
    :align: center
    :class: image-border

You can now access the openmediavault web interface through your browser.(:red:`Replace <IPADDRESS> with your Raspberry Pi's IP address.`)

.. code-block:: console

    http://<IPADDRESS>


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_06.png
    :align: center
    :class: image-border

4.2 Configuring openmediavault
******************************

4.2.1 Changing the Password & Adding Dashboard Widgets
======================================================

After the openmediavault interface loads in your browser, first change the display language. Then log in using the default username **admin** and password **openmediavault** to proceed.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_07.png
    :align: center
    :class: image-border


After logging in, change the default password to prevent unauthorized access. Click the |icon_user| icon in the upper-right corner, select "Change Password", enter your new password, and click "Save" to confirm.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_09.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_10.png
    :align: center
    :class: image-border


Next, add commonly used information widgets to the dashboard for real-time system monitoring. Click the |icon_user| icon in the upper-right corner, select "Dashboard", check the system information boxes you want to display, and click "Save" to confirm. (For configuration instructions, refer to :asset:`Dashboard Settings <Dashboard settings.png>`.)


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_11.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_12.png
    :align: center
    :class: image-border

You can now view your Raspberry Pi NAS system's real-time status information on the dashboard.


.. image:: ../_static/imgs/3_NAS_Operating_Systems/3_NAS_Operating_Systems_00.png
    :align: center
    :class: image-border

4.2.2 Adding Disks to the NAS & Creating a Shared Folder
========================================================


Expand "Storage" -> "Disks" in the left menu. You will see the disks connected to your Raspberry Pi 5. Select the disk you want to wipe. (If the disk already contains the Raspberry Pi OS installation, the "eraser" icon (|icon_eraser|) will be unavailable. Please select another disk.) Click the "eraser" icon to wipe the disk and restore it to a state suitable for use with openmediavault.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_14.png
    :align: center
    :class: image-border

A confirmation window will appear. Check the "Confirm" box and click "Yes".

:red:`Note: This operation will permanently erase all data on the disk. Be sure to back up any important data beforehand.`


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_15.png
    :align: center
    :class: image-border

Select the "Quick" mode.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_16.png
    :align: center
    :class: image-border

When "**END OF LINE**" appears, the wiping process is complete. Click "Close".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_17.png
    :align: center
    :class: image-border


After wiping the disk, go to the "File Systems" tab and click the |icon_plus| icon. Select "EXT4" as the file system type (recommended to reduce performance overhead on Raspberry Pi devices). If the disk already has a file system, click the icon |icon_play| instead to proceed directly to the next steps.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_20.png
    :align: center
    :class: image-border

Select the disk to be formatted with the EXT4 file system and click "Save".

If the "**END OF LINE**" message appears after the operation, the process has completed successfully. Click "Close" to exit the current window.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_21.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_22.png
    :align: center
    :class: image-border

Select the disk to be mounted, set the warning threshold, add a label, and click "Save" to complete the mounting process.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_23.png
    :align: center
    :class: image-border


After saving, the disk status will show as "Available" in the File Systems section. A yellow notification bar will appear at the top of the page. Be sure to click the icon |icon_check| to apply the changes.

:red:`Note: This step is required for all subsequent configuration changes to take effect.`


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_25.png
    :align: center
    :class: image-border

Click "Yes" to apply the configuration changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_26.png
    :align: center
    :class: image-border


Go to "Shared Folders" and click the |icon_plus| icon to create a new shared folder on this disk.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_27.png
    :align: center
    :class: image-border

Enter a name for the shared folder, select the mounted disk, configure the permissions and tags, and click "Save" to confirm. (The relative path can be left blank.)


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_28.png
    :align: center
    :class: image-border


The newly created **sda1_shared** folder will now appear in the shared folders list. A yellow notification bar will appear at the top of the page. Be sure to click the |icon_apply| icon to apply the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_30.png
    :align: center
    :class: image-border

4.2.3 Enabling SMB/CIFS
=======================

To make shared folders accessible on the network, you need to enable a protocol such as SMB. Go to "Services" -> "SMB/CIFS" -> "Settings", check "Enable", and click "Save" at the bottom of the page to enable the service. Please note that SMB must also be enabled individually for each shared folder.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_31.png
    :align: center
    :class: image-border


After saving, a yellow notification bar will appear at the top of the page. Be sure to click the |icon_apply| icon to apply the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_32.png
    :align: center
    :class: image-border


Expand "SMB/CIFS" and select "Shares". Click the |icon_plus| icon to add the shared folder you created to the list.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_33.png
    :align: center
    :class: image-border

Select the **sda1_shared** shared folder, set "Public" to "No" (allowing access only to authorized users), configure "Read-only" as needed (the default is read/write), and click "Save" at the bottom of the page to confirm the settings.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_34.png
    :align: center
    :class: image-border


The newly added **sda1_shared** folder will now appear in the SMB shared folder list. A yellow notification bar will appear at the top of the page. Be sure to click the |icon_apply| icon to apply the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_35.png
    :align: center
    :class: image-border

4.2.4 Adding Users
====================


Go to "Users" -> "Users", click the |icon_plus| icon, and select "Create" to add a new user to openmediavault. You can later use this username and password to access the shared folders.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_36.png
    :align: center
    :class: image-border

Enter the username and password. Scroll to the bottom of the page and click "Save" to save the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_37.png
    :align: center
    :class: image-border


You can now see that the user **pi-nas** has been created. A yellow notification bar will appear at the top of the page. Be sure to click the |icon_apply| icon to apply the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_38.png
    :align: center
    :class: image-border

4.2.5 Enabling Wi-Fi for openmediavault
=======================================


If you need to configure a Wi-Fi connection, go to "Network" -> "Interfaces", click the |icon_plus| icon, and select "Wi-Fi".

Note: Wireless connections may have slower transfer speeds or less stable connectivity due to bandwidth limitations or signal fluctuations. If you do not need Wi-Fi, proceed directly to the :ref:`next step <fnk0109/codes/tutorial/4_installing_openmediavault_nas:4.3 accessing the raspberry pi nas>`.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_39.png
    :align: center
    :class: image-border

Select wlan0 in the "Device" field, then enter your Wi-Fi **SSID** (network name) and **Password** carefully. Incorrect information will cause the connection to fail. Set IPv4 to DHCP, scroll to the bottom of the page, and click "Save" to confirm the settings.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_40.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_41.png
    :align: center
    :class: image-border


The wlan0 network interface will now appear in the list. A yellow notification bar will appear at the top of the page. Be sure to click the icon |icon_apply| to apply the changes.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_42.png
    :align: center
    :class: image-border

4.3 Accessing the Raspberry Pi NAS
**********************************

After completing the configuration, you can directly access the shared storage on your Raspberry Pi NAS from your computer.

The following sections describe how to access the Raspberry Pi NAS on different operating systems:

:ref:`MAC OS <fnk0109/codes/tutorial/4_installing_openmediavault_nas:mac os>`

:ref:`Windows OS <fnk0109/codes/tutorial/4_installing_openmediavault_nas:windows os>`

MAC OS
====================

From the "Go" menu, select "Connect to Server" (or press Command + K), enter ``smb://<IPADDRESS>`` (:red:`Note: Replace <IPADDRESS> with the actual IP address of your Raspberry Pi`), and then click "Connect".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_43.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_44.png
    :align: center
    :class: image-border

Select "Registered User", enter the username pi-nas and your password, and then click "Connect".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_45.png
    :align: center
    :class: image-border

MacOS will automatically open an access window for **sda1_shared**, allowing you to drag and drop files directly for transfer.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_46.png
    :align: center
    :class: image-border

Windows OS
====================

Open File Explorer and select "Map network drive".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_47.png
    :align: center
    :class: image-border

Enter ``\\<IPADDRESS>\Shared`` (:red:`Note: Replace <IPADDRESS> with the actual IP address of your Raspberry Pi, and Shared with the name of the shared folder you created`). Check the box for "Connect using different credentials", and then click "Finish".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_48.png
    :align: center
    :class: image-border

Enter your username and password, then click "OK".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_49.png
    :align: center
    :class: image-border

You can now see that **sda1_shared** has been successfully added, and you can begin accessing this shared folder.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_50.png
    :align: center
    :class: image-border

The file test_file.txt has been copied to the **sda1_Shared** shared folder, with a measured transfer rate of 114 MB/s, reaching the theoretical maximum speed of the Raspberry Pi's wired network.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_51.png
    :align: center
    :class: image-border

.. |icon_user| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_08.png
   :class: inline-icon

.. |icon_eraser| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_13.png
   :class: inline-icon

.. |icon_plus| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_18.png
   :class: inline-icon

.. |icon_play| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_19.png
   :class: inline-icon

.. |icon_check| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_24.png
   :class: inline-icon

.. |icon_apply| image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_29.png
   :class: inline-icon
