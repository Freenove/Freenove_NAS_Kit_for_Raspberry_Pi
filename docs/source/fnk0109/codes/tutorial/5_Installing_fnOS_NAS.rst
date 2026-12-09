########################################
Chapter 5 Installing fnOS NAS (Optional)
########################################

Cautions
********************


* **Project Copyright:** The copyright of fnOS software and its related components belongs to the official Feiniu Private Cloud team. Freenove has adapted fnOS as an excellent NAS operating system option for Raspberry Pi and provides tutorials to help users get started. The use of the software and its intellectual property is subject to the official Feiniu End User License Agreement.

* **Supported Protocols:** The system natively supports mainstream file-sharing protocols such as SMB, NFS, WebDAV, and FTP. It also includes a complete suite of private cloud applications, including Docker container management, Feiniu Movies, and Feiniu Photos.

* **Pricing:** fnOS is currently free for personal, non-commercial users. Please note that we cannot guarantee it will remain free of charge in the future.

* **Seeking Help:** If you encounter any issues after carefully following this tutorial, please do not hesitate to contact our support team at `support@freenove.com <mailto:support@freenove.com>`_.

* **Important Note:** This project's API and user interface are entirely dependent on fnOS. Should the official fnOS team cease to provide these components, we will also remove the corresponding documentation, tutorials, and code.

Disclaimer
********************

FnOS is a NAS operating system independently developed by a third-party team. Its official website is:

https://www.fnnas.com/

We have adapted it solely for third-party learning and fnOS NAS functionality testing, without any commercial promotion or application. This tutorial is intended only as supplementary learning material for enthusiasts.

Important Notes:


1. Since fnOS is a third-party operating system, if you have any questions or encounter issues during system installation, bug troubleshooting, or software use, we recommend submitting your feedback in the Official Sections of the Feiniu community:

   https://club.fnnas.com/forum.php?gid=1

2. For advanced features and practical tutorials, including Docker application deployment, tips and guides, virtual machine configuration, and hardware discussions, please visit the "Feature Discussions" section of the Feiniu community:

   https://club.fnnas.com/forum.php?gid=5

**If you have any questions, please feel free to contact us at** `support@freenove.com <mailto:support@freenove.com>`_.

5.1 Configuring fnOS
********************

Flashing fnOS
====================

Since fnOS is a prebuilt, standalone system image, there is no need to run complicated installation scripts in the terminal as with openmediavault. Once the image has been flashed, simply insert the SD card or USB drive into the Raspberry Pi and connect the power supply. You can then access the web management interface directly through your browser (:red:`replace <IPADDRESS> with your Raspberry Pi's IP address`). You can refer to Section 1.3 in the ":ref:`Installing Raspberry Pi OS.pdf <fnk0109/codes/tutorial/installing_raspberry_pi_os:installing raspberry pi os>`" to check its current IP address.

.. code-block:: console

    http://<IPADDRESS>:5666


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_00.png
    :align: center
    :class: image-border

:combo:`red font-bolder:Note: If you have not yet flashed the fnOS system image, please refer to Section 1.2.2 (Custom System Image) in the "`:ref:`Installing Raspberry Pi OS.pdf <fnk0109/codes/tutorial/installing_raspberry_pi_os:installing raspberry pi os>`:combo:`red font-bolder:" document in the same directory.`

:combo:`red font-bolder:The fnOS interface currently supports Simplified Chinese only. If you need to display it in another language, we recommend using your browser's built-in translation feature (such as the page translation feature in Chrome or Edge) to help with the configuration.`

5.1.1 Changing the Password & Adding Dashboard Widgets
======================================================

When you first access the fnOS page in your browser, click the "Start your NAS journey" button in the center of the screen to enter the system initialization wizard.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_01.png
    :align: center
    :class: image-border

Follow the on-screen instructions to enter the equipment name, super administrator account, and login password. Check the box for "I have read and agree to the Privacy Policy and Terms of Service", then click the "Enter fnOS" button at the bottom to complete the initialization and enter the system desktop.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_02.png
    :align: center
    :class: image-border

Click the expand icon in the upper-right corner of the desktop to view the device status in the dashboard.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_03.png
    :align: center
    :class: image-border

5.1.2 Creating a Storage Space & Shared Folder
==============================================

Go to "System Settings" -> "Storage space management" -> "Create storage space".


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_04.png
    :align: center
    :class: image-border

Select the file system type. We recommend choosing "**ext4**" here. Then click "Next step" to continue.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_05.png
    :align: center
    :class: image-border

Select the hard drive and choose "**Basic**" as the storage mode. Then click "Next step" to continue.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_06.png
    :align: center
    :class: image-border

In this step, you can select the users who are allowed to access this storage space and set a storage capacity quota as needed (the default option is "No restrictions"). Then click "Next step" to continue.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_07.png
    :align: center
    :class: image-border

Choose whether to perform a read/write test based on your hard drive's condition: **Execution** performs a full scan, including a bad sector check. It is thorough but takes longer, so it is recommended for older drives. **Skip** skips the scan and formats, partitions, and mounts the drive in seconds. It is recommended for new drives.

:red:`Warning: Before creating the storage space, make sure you have backed up all data on the storage device. This operation will permanently erase all data on the device. If you have completed the backup, click "Create" to continue.`


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_08.png
    :align: center
    :class: image-border

Enter the administrator password and click "Start formatting". Wait for the creation process to complete.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_09.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_10.png
    :align: center
    :class: image-border

Once complete, "Storage space 1" will show as "normal" on the "Storage space management" page.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_11.png
    :align: center
    :class: image-border

Return to the system desktop and go to "File Management" -> "My Files" -> "New Folder" to create a shared folder.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_12.png
    :align: center
    :class: image-border

Enter sda1_shared as the folder name, select "Storage space 1" as the storage location, and click "Sure".


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_13.png
    :align: center
    :class: image-border

Configure folder sharing by right-clicking the newly created sda1_shared folder and selecting "Shared with users of this device" from the context menu.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_14.png
    :align: center
    :class: image-border

In the "Shared settings" window that appears, click the “ New” button to add a sharing recipient.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_15.png
    :align: center
    :class: image-border

Switch to the "User Group" tab, check "Users (1)", and click the permissions dropdown menu. Select the appropriate permissions according to your needs. Here, we select "Reading and writing". Finally, click "Sure" to continue. Return to the sharing settings window, where you can see that the user group has been added successfully.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_16.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_17.png
    :align: center
    :class: image-border

5.1.3 Enabling SMB/CIFS
=======================

Go to "System Settings" and select "File sharing protocol" from the left menu. On the "SMB" tab, you will see that "SMB service" is enabled by default. If you need to enable WebDAV, FTP, NFS, or DLNA, you can also switch to the corresponding tab and enable the service. The "Connection method" section at the bottom of the page provides connection paths for Windows and macOS. Simply enter the corresponding address on your computer as instructed to mount the shared folder.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_18.png
    :align: center
    :class: image-border

5.1.4 Adding Users
====================

Go to "System Settings" -> "User Management" -> "+ New users" to create a new user.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_19.png
    :align: center
    :class: image-border

Select "Regular users" as the user type, then enter the username, password, and other required information. Click "Next step" to continue. Set the storage quota for this user as needed (leave it blank for unlimited storage), then click "Create user" to finish.

:red:`Note: fnOS uses a multi-user isolation mechanism. When you later access LAN shared folders from your computer using the newly created regular user account, the folders will automatically appear under the "<admin> shared with me" directory. This is normal.`


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_20.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_21.png
    :align: center
    :class: image-border

5.1.5 Enabling Wi-Fi for fnOS
=============================

Go to "System Settings" -> "Network settings". In the wireless network adapter (wlan0) section, click the "..." icon on the far right and select "Edit".


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_22.png
    :align: center
    :class: image-border

Select your Wi-Fi network from the list that appears, enter the password, and click "Sure" to connect.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_23.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_24.png
    :align: center
    :class: image-border

Once connected, the wireless adapter status will turn green and display "Connected". You can then view the wireless network details.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_25.png
    :align: center
    :class: image-border

5.2 Accessing the Raspberry Pi NAS
**********************************

After completing the configuration, you can directly access the shared storage on your Raspberry Pi NAS from your computer.

The following sections describe how to access the Raspberry Pi NAS on different operating systems:

:ref:`MAC OS <fnk0109/codes/tutorial/5_installing_fnos_nas:mac os>`

:ref:`Windows OS <fnk0109/codes/tutorial/5_installing_fnos_nas:windows os>`

MAC OS
====================

From the "Go" menu, select "Connect to Server" (or press Command + K), enter ``smb://<IPADDRESS>`` (:red:`Note: Replace <IPADDRESS> with the actual IP address of your Raspberry Pi`), and then click "Connect".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_43.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_44.png
    :align: center
    :class: image-border

Select "Registered User", enter the username pi and your password, and then click "Connect".


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_26.png
    :align: center
    :class: image-border

MacOS will automatically open an access window for **sda1_shared**, allowing you to drag and drop files directly for transfer.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_46.png
    :align: center
    :class: image-border

If you are using a regular user account. Select "Registered User", enter the username pi-nas and your password, and then click "Connect".(:red:`Since fnOS only supports Chinese, it is normal for the path to contain Chinese characters.`)


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_27.png
    :align: center
    :class: image-border


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_28.png
    :align: center
    :class: image-border

Windows OS
====================

Open File Explorer and select "Map network drive".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_47.png
    :align: center
    :class: image-border

Enter ``\\<IPADDRESS>\Shared`` (:red:`Note: Replace <IPADDRESS> with the actual IP address of your Raspberry Pi, and Shared with the name of the shared folder you created`). Check the box for "Connect using different credentials", then click "Finish".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_48.png
    :align: center
    :class: image-border

Enter your username and password, then click "OK".


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_29.png
    :align: center
    :class: image-border

You can now see that **sda1_shared** has been successfully added, and you can begin accessing this shared folder.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_50.png
    :align: center
    :class: image-border

If you are using a regular user account, change the mapped network path to ``\\<IPADDRESS>\<admin> pi共享给我\Shared`` (:red:`Note: Replace <admin> with the name of your super administrator account. Since fnOS only supports Chinese, it is normal for the path to contain Chinese characters.`)


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_30.png
    :align: center
    :class: image-border

Enter your username and password, then click "OK".


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_49.png
    :align: center
    :class: image-border

You can now see that **sda1_shared** has been successfully added, and you can begin accessing this shared folder.


.. image:: ../_static/imgs/5_Installing_fnOS_NAS/5_Installing_fnOS_NAS_31.png
    :align: center
    :class: image-border

The file test_file.txt has been copied to the **sda1_Shared** shared folder, with a measured transfer rate of 114 MB/s, reaching the theoretical maximum speed of the Raspberry Pi's wired network.


.. image:: ../_static/imgs/4_Installing_OpenMediaVault_NAS/4_Installing_OpenMediaVault_NAS_51.png
    :align: center
    :class: image-border
