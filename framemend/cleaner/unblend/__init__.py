# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Overlay reversal for clips that carry one measured, owner-verified mark.

The other cleaners paint new content over the marked area. This one computes the
picture back: a translucent overlay whose opacity is known exactly can be
subtracted. It therefore needs a *profile*, the measured mark of one account, and
it refuses clips whose mark names any other account.
"""
