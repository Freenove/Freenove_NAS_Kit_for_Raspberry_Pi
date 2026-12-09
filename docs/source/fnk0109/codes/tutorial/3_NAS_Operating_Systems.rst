###############################
Chapter 3 NAS Operating Systems
###############################

We currently provide user guides for two NAS operating systems: OpenMediaVault and fnOS.

This kit also features excellent hardware compatibility. In theory, as long as the operating system supports the I2C bus protocol and provides a Python environment, the hardware monitoring, temperature-based fan speed control, and power management services should all work properly. We will not provide further demonstrations for other systems here, so feel free to explore and experiment on your own.


.. warning::
    
    Since the NAS operating systems and related software are independently developed and maintained by third parties, we cannot guarantee the security of your data. If you encounter any system- or software-related issues, we will do our best to help troubleshoot and identify the cause. However, due to limitations in access to third-party underlying systems, we may be unable to assist with certain in-depth issues. We recommend submitting feedback through the relevant official support channels.

Introduction to OpenMediaVault
******************************

Official website: https://www.openmediavault.org/

Openmediavault is a free, open-source network-attached storage (NAS) solution based on Debian Linux. It lets you store, share, and back up your data on hardware you control, without relying on external cloud providers.

Files are stored on your own hardware, with access and sharing configured to suit your needs. Ready-to-use services make it easy to store, share, and back up data through a straightforward web interface. Plugins extend the system with additional functionality.

Designed primarily for homes and small offices, but not limited to these environments, openmediavault makes self-managed storage accessible without requiring extensive technical knowledge.

:red:`Note: Like other NAS solutions, openmediavault requires full and exclusive control over the operating system configuration. It cannot run inside a container, and a graphical desktop environment cannot be installed alongside it.`

The following image shows the openmediavault web interface:


.. image:: ../_static/imgs/3_NAS_Operating_Systems/3_NAS_Operating_Systems_00.png
    :align: center
    :class: image-border

Introduction to fnOS
********************

Official website: https://www.fnnas.com/

fnOS is a next-generation NAS operating system based on Debian, designed for personal and home use. In addition to supporting mainstream file-sharing protocols and Docker containers, it includes Feiniu Movies, which automatically fetches movie and TV show information to create a poster wall, and Feiniu Photos, which automatically backs up photos across devices. With its modern interface and cross-platform clients, fnOS is easy to use even for beginners, making private cloud storage simple to manage.

:red:`Note: fnOS typically requires dedicated system storage, so we recommend installing it on a separate system drive. An Ethernet connection is required during initial setup to initialize the system and bind your account. We also recommend using the Feiniu mobile app and desktop client for a better remote access and media streaming experience.`

:red:`The fnOS interface currently supports Simplified Chinese only. To use other languages, you can use your browser's built-in translation feature (such as Chrome or Edge translation) during setup.`

The following image shows the fnOS web interface:


.. image:: ../_static/imgs/3_NAS_Operating_Systems/3_NAS_Operating_Systems_01.png
    :align: center
    :class: image-border

:red:`Both NAS systems are independently developed and maintained by third-party teams or open-source communities. This tutorial covers only their deployment on Raspberry Pi hardware and basic usage. For system bugs or issues with specific features, please contact the respective official website or community forum.`

Please choose your preferred system: :ref:`Install OpenMediaVault NAS <fnk0109/codes/tutorial/4_installing_openmediavault_nas:chapter 4 installing openmediavault nas (optional)>` or :ref:`Install fnOS NAS <fnk0109/codes/tutorial/5_installing_fnos_nas:chapter 5 installing fnos nas (optional)>`.
