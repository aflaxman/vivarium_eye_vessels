The margin to the filter is not the same for the two, though. On OCTA-500 the U-Net trained on the
earlier simulator's set is {OCTA500_UNET_BELOW_FILTER} below the adaptive threshold in Dice (better on
{OCTA500_UNET_WINS} eyes) and the full-resolution network {OCTA500_FRNET_BELOW_FILTER} (better on
{OCTA500_FRNET_WINS}), which is level with it: less than a second training would change (section 11,
point 7). The U-Net suffices to rank simulators against each other. Whether a simulator is below a
filter or level with it on OCTA-500 should be read from both networks, and the sentence above, that
the earlier simulator does not beat the filters, holds for the full-resolution network only as "does
not beat", not as "is below".
