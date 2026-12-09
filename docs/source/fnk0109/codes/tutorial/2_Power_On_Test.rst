#######################
Chapter 2 Power-On Test
#######################

2.1 What to Expect on First Startup
***********************************

When first powered on, the Raspberry Pi does not communicate with the GPIO Board. The board therefore operates independently in its default mode, as described below.


.. image:: ../_static/imgs/2_Power_On_Test/2_Power_On_Test_00.png
    :align: center
    :class: image-border


1. After passing the hardware self-test, the system starts the Raspberry Pi and plays a three-note startup chime (Do-Re-Mi). The hard drives then power on sequentially, with a short beep for each channel and a longer beep when all drives are powered on.

2. The power button's LED ring lights up. The leftmost LED above it **stays on as the power indicator**, while the other five indicate drive activity, flashing during read/write and off for unused channels.

3. The cooling fan runs a 3-second startup self-test, then enters adaptive temperature control mode.

If your device behaves as described above, the hardware is working properly. Proceed to the next steps.

**Troubleshooting Guide:**

1. **Continuous short beeps (Beep-Beep-Beep...)**: Abnormal voltage detected. Disconnect the power immediately! Check that the power adapter output is within 12–23V and inspect the internal wiring for short circuits or reversed connections.

2. The power button's LED ring and all indicator LEDs remain off: Check the cable connections between the PCIe to SATA Adapter and Power Board.

3. The fan does not spin at all: Check that the fan cable is securely connected.

:combo:`red font-bolder:If you have any questions about the above, please contact us at` `support@freenove.com <mailto:support@freenove.com>`_.

2.2 Inserting and Removing the SD Card
**************************************


.. image:: ../_static/imgs/2_Power_On_Test/2_Power_On_Test_01.png
    :align: center
    :class: image-border

Insert the SD card into the spring-loaded TF card slot on the front of the case, :red:`with the gold contacts facing down`.

Push the SD card in until you hear a click, indicating it is locked in place.

To eject the SD card, press it in again until it clicks and pops out.
