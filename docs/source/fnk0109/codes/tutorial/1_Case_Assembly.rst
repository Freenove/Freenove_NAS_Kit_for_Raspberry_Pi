#######################
Chapter 1 Case Assembly
#######################

It is recommended to assemble and use the Freenove NAS Kit for Raspberry Pi according to this tutorial. Failure to follow these instructions may result in incorrect installation or device damage. Before getting started, please check all parts against the parts list. If any components are missing, do not proceed with assembly. Instead, email our support team at `support@freenove.com <mailto:support@freenove.com>`_ to request the missing parts.

**Make sure the device is powered off before assembly.**

Click ":pdf:`Freenove_NAS_Kit_Assembly.pdf`" to follow the assembly instructions, or continue reading the detailed steps below.

1.1 Raspberry Pi Tray Assembly
******************************

1.1.1 Installing the GPIO Board
===============================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Install the M2.5x4+3 Brass Standoff and M2.5x22 Brass Standoff into the four mounting holes of the Raspberry Pi 5, as shown below.

    * - |img3|

    * - :combo:`red font-bolder:Step 2: Connect the PCIe Cable to the PCIe interface on the Raspberry Pi 5. (Make sure the cable contacts face the correct direction, as shown in the enlarged view.)`

    * - |img4|

    * - :combo:`red font-bolder:Step 3: Connect the FPC Cable to the I2C interface on the GPIO Board. (Make sure the cable contacts face the correct direction, as shown in the enlarged view.)`

    * - |img5|

    * - Step 4: Align the **female header** on the GPIO Board with the **GPIO header** on the Raspberry Pi 5, then press down to connect them. (:combo:`red font-bolder:Caution: Proper alignment is essential. Incorrect alignment may cause a short circuit and permanently damage the device.`)

    * - |img6|

    * - Step 5: Secure the GPIO Board to the Raspberry Pi 5 using the M2.5x4 Screws.

    * - |img7|

1.1.2 Installing the Power Board
================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Align the Type-C and HDMI ports on the Raspberry Pi 5 with those on the Power Board, then insert the Power Board into the Raspberry Pi 5.

    * - |img8|

    * - Step 2: Connect the SD Card Cable, inserting the **“To Pi" end** into the Raspberry Pi 5 **SD card slot** and the **"To Adapter" end** into the Power Board's **SD Card** interface.(:red:`Ensure the contacts face the correct direction.`)

    * - |img9|

    * - Step 3: Slide the assembly into the Raspberry Pi Tray from the left, aligning its ports with the right-side openings and its mounting holes with the tray posts. Secure the Power Board using the M2.5x4 Screws.

    * - |img10|

    * - Step 4: From the tray bottom, secure the Raspberry Pi 5 using M2.5x4 Countersunk Head Screws.

    * - |img11|

1.1.3 Installing the PCIe to SATA Adapter
=========================================


.. table::
    :align: center
    :class: table-line
    :widths: grid

    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 1: Remove the protective film from the 14×14×4mm Heatsink and attach it to the chip on the back of the PCIe to SATA Adapter :red:`in the orientation shown below`.                                                                                                          |
    |                                                                                                                                                                                                                                                                                  |
    | |img12|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 2: Secure the PCIe to SATA Adapter to the Raspberry Pi Tray using M2.5x4 Screws.                                                                                                                                                                                            |
    |                                                                                                                                                                                                                                                                                  |
    | |img13|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 3: Connect the other end of the PCIe Cable to the **PCIe IN interface** on the PCIe to SATA Adapter. (:combo:`red font-bolder:Make sure the cable contacts face the correct direction, as shown in the enlarged view.`)                                                     |
    |                                                                                                                                                                                                                                                                                  |
    | |img14|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 4: Connect the GPIO Board's FPC Cable to the **I2C interface**, :red:`contacts facing the correct direction`.                                                                                                                                                               |
    |                                                                                                                                                                                                                                                                                  |
    | |img15|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 5: Connect one end of the other FPC Cable to the **LED interface** on the PCIe to SATA Adapter and the other end to the **HDD LED interface** on the Power Board, :red:`contacts correctly oriented at both ends.`                                                          |
    |                                                                                                                                                                                                                                                                                  |
    | |img16|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 6: Connect one end of the PH2.0mm 4-Pin Same-Direction Cable to the **PWR interface** on the PCIe to SATA Adapter and the other end to the **POWER OUTPUT interface** on the Power Board. (:combo:`red font-bolder:Connect the red wire to “+” and the black wire to “-”`.) |
    |                                                                                                                                                                                                                                                                                  |
    | |img17|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | :combo:`red font-bolder:Note: This slot supports SATA SSDs (B+M Key) only, NOT NVMe SSDs. Carefully check your SSD specifications and model before installation. Incompatible SSDs will not be recognized by the system. If you do not need to install an SSD, skip this step.`  |
    |                                                                                                                                                                                                                                                                                  |
    | Step 7: Depending on the size of your SATA SSD (2242 or 2280), install the M2.5x4+3 Brass Standoff into the corresponding mounting hole on the PCIe to SATA Adapter.                                                                                                             |
    |                                                                                                                                                                                                                                                                                  |
    | |img18|                                                                                                                                                                                                                                                                          |
    |                                                                                                                                                                                                                                                                                  |
    | Align the notch in the SATA SSD's contacts with the key in the M.2 slot, then insert the SSD at a slight angle.                                                                                                                                                                  |
    |                                                                                                                                                                                                                                                                                  |
    | |img19|                                                                                                                                                                                                                                                                          |
    |                                                                                                                                                                                                                                                                                  |
    | Gently press down the end of the SSD and secure it using an M2.5x4 Screw.                                                                                                                                                                                                        |
    |                                                                                                                                                                                                                                                                                  |
    | |img20|                                                                                                                                                                                                                                                                          |
    +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

1.1.4 Installing the Power Button
=================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Fit the rubber ring onto the 12mm LED Power Button, then insert it into the circular opening in the Raspberry Pi Tray. Secure it from the inside using the M12 Nut.

    * - |img21|

    * - Step 2: Connect the quick-disconnect terminals of the 7cm SH1.0mm-to-quick-disconnect terminal cable (red/black) to the 12mm LED Power Button.(:red:`Note: Connect the red wire to the button’s “+“ terminal and the black wire to the “–“ terminal`). Then connect the quick-disconnect terminals of the 7cm 1.25mm-to-2.8mm quick-disconnect terminal cable (yellow/yellow) to the remaining terminals on the button.

    * - |img22|

    * - Step 3: Connect the SH1.0mm connector end of the 7cm SH1.0mm-to-quick-disconnect terminal cable (red/black) to the **SW LED interface** on the Power Board. Then connect the 1.25mm connector end of the 7cm 1.25mm-to-2.8mm quick-disconnect terminal cable (yellow/yellow) to the **SW interface**.

    * - |img23|

1.2 Installing 2.5-inch / 3.5-inch Hard Drives
**********************************************

Choose the installation method that matches the size of your hard drive: :ref:`3.5-inch <fnk0109/codes/tutorial/1_case_assembly:installing a 3.5-inch hard drive>` or :ref:`2.5-inch <fnk0109/codes/tutorial/1_case_assembly:installing a 2.5-inch hard drive>`.

Installing a 3.5-inch Hard Drive
================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Insert four Drive Rubber Rings into the corresponding mounting holes on both sides of the tray, from the inside out.

    * - |img24|

    * - Step 2: Place the 3.5-inch hard drive flat in the tray and align its side mounting holes with the holes in the tray. Secure it using four dedicated 3.5-inch Hard Drive Screws, passing them through the Drive Rubber Rings.

    * - |img25|

Installing a 2.5-inch Hard Drive
================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Insert four Drive Rubber Rings into the corresponding mounting holes on the bottom of the tray, from the bottom up.

    * - |img26|

    * - Step 2: Place the 2.5-inch hard drive flat in the tray and align its bottom mounting holes with the holes in the tray. From the bottom, secure it using four dedicated 2.5-inch Hard Drive Screws, passing them through the Drive Rubber Rings.

    * - |img27|

1.3 Final Case Assembly
***********************

1.3.1 Installing the Hard Drive Tray and Raspberry Pi Tray
==========================================================


.. table::
    :align: center
    :class: table-line
    :widths: grid

    +-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 1: Slide the assembled hard drive tray into the case along the guide rails until it clicks into place.                                                                                                                                   |
    |                                                                                                                                                                                                                                               |
    | |img28|                                                                                                                                                                                                                                       |
    |                                                                                                                                                                                                                                               |
    | :combo:`red font-bolder:Note: Install 1–4 2.5-inch or 3.5-inch hard drives as needed, depending on your storage requirements.`                                                                                                                |
    +-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 2: Attach the metal dust filter to the case. (:combo:`red font-bolder:Note: The magnetic force is strong, so take care not to pinch your fingers when attaching the filter. Make sure the removal notch faces upward for easy removal`.) |
    |                                                                                                                                                                                                                                               |
    | |img29|                                                                                                                                                                                                                                       |
    +-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 3: Carefully slide the assembled Raspberry Pi Tray along the bottom guide rails until fully inserted.                                                                                                                                    |
    |                                                                                                                                                                                                                                               |
    | |img30|                                                                                                                                                                                                                                       |
    +-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
    | Step 4: Secure the Raspberry Pi Tray using M2.5x4 Screws.                                                                                                                                                                                     |
    |                                                                                                                                                                                                                                               |
    | |img31|                                                                                                                                                                                                                                       |
    +-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

1.3.2 Installing the Light Pipes and Thumb Screw
================================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: Insert the Light Pipes into the six indicator holes above the Power Button and press them into place.

    * - |img32|

    * - Step 2: Install the Thumb Screw on the Raspberry Pi Tray for easier removal. This step is optional.

    * - |img33|

1.3.3 Removing the Acrylic Protective Film
==========================================


.. list-table::
    :align: center
    :class: table-line

    * - Step 1: The protective film prevents scratches on the acrylic panel. If desired, remove the acrylic panel, peel off the protective film, and then reinstall the panel.

    * - |img34|


.. |img3| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_00.png
   :width: 49%
   :class: no-scaled-link
.. |img4| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_01.png
.. |img5| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_02.png
.. |img6| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_03.png
.. |img7| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_04.png
   :width: 84%
   :class: no-scaled-link
.. |img8| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_05.png
.. |img9| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_06.png
.. |img10| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_07.png
   :width: 43%
   :class: no-scaled-link
.. |img11| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_08.png
   :width: 42%
   :class: no-scaled-link
.. |img12| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_09.png
   :width: 58%
   :class: no-scaled-link
.. |img13| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_10.png
   :width: 58%
   :class: no-scaled-link
.. |img14| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_11.png
.. |img15| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_12.png
.. |img16| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_13.png
.. |img17| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_14.png
.. |img18| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_15.png
   :width: 58%
   :class: no-scaled-link
.. |img19| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_16.png
   :width: 58%
   :class: no-scaled-link
.. |img20| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_17.png
   :width: 58%
   :class: no-scaled-link
.. |img21| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_18.png
   :width: 60%
   :class: no-scaled-link
.. |img22| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_19.png
.. |img23| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_20.png
.. |img24| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_21.png
   :width: 58%
   :class: no-scaled-link
.. |img25| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_22.png
.. |img26| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_23.png
   :width: 58%
   :class: no-scaled-link
.. |img27| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_24.png
   :width: 58%
   :class: no-scaled-link
.. |img28| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_25.png
   :width: 64%
   :class: no-scaled-link
.. |img29| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_26.png
.. |img30| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_27.png
   :width: 64%
   :class: no-scaled-link
.. |img31| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_28.png
   :width: 64%
   :class: no-scaled-link
.. |img32| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_29.png
.. |img33| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_30.png
.. |img34| image:: ../_static/imgs/1_Case_Assembly/1_Case_Assembly_31.png
   :width: 61%
   :class: no-scaled-link
