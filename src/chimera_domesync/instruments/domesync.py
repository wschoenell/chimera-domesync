# SPDX-FileCopyrightText: 2015-present William Schoenell <wschoenell@gmail.com>
# SPDX-License-Identifier: GPL-2.0-or-later

"""Meta-dome that synchronizes a real dome with a German equatorial mount."""

import functools

from chimera.instruments.dome import DomeBase

from chimera_domesync.util.dome_track import AzimuthModel

__all__ = ["DomeSync"]


class DomeSync(DomeBase):
    """
    Meta-dome that acts like a normal dome but translates the telescope
    position of a German equatorial mount to the dome azimuth that keeps
    the telescope pointing through the dome slit.

    All dome operations are delegated to the real dome given in the
    'dome' configuration parameter, which should be kept in Stand mode.
    """

    __config__ = {
        "device": "Virtual",
        "dome": None,  # location of the real dome, i.e. '/FakeDome/fake'
        "site": "/Site/0",
        "telescope": "/Telescope/0",
        "az_resolution": 1,  # if None, use the real dome az_resolution
        # geometry of the dome/mount (all lengths in the same unit)
        "dome_radius": 147,
        "mount_dec_height": 0,
        "mount_dec_length": 49.2,
        "mount_dec_offset": 0,
    }

    def __start__(self):
        super().__start__()
        self.set_hz(1.0 / 30.0)

    @property
    @functools.cache
    def site(self):
        return self.get_proxy(self["site"])

    @property
    @functools.cache
    def dome(self):
        dome = self.get_proxy(self["dome"])
        if self["az_resolution"] is None:
            self["az_resolution"] = dome["az_resolution"]
        return dome

    @property
    @functools.cache
    def model(self):
        return AzimuthModel(
            self.site.latitude_in_degs(),
            self["dome_radius"],
            self["mount_dec_height"],
            self["mount_dec_length"],
            self["mount_dec_offset"],
        )

    def _get_telescope_az(self) -> float:
        """
        Return the dome azimuth needed to keep the slit in front of the
        telescope, instead of the plain telescope azimuth.
        """
        if not self.telescope.ping():
            self.log.warning(
                f"Could not contact {self['telescope']}, switching to Stand mode."
            )
            self.stand()
            return self.get_az()

        ra, dec = self.telescope.get_position_ra_dec()
        return self.model.solve_dome_azimuth(ra, dec, self.site.lst_in_rads())

    def slew_to_az(self, az: float) -> None:
        return self.dome.slew_to_az(az)

    def is_slewing(self) -> bool:
        return self.dome.is_slewing()

    def abort_slew(self) -> None:
        return self.dome.abort_slew()

    def get_az(self) -> float:
        return self.dome.get_az()

    def open_slit(self) -> None:
        return self.dome.open_slit()

    def close_slit(self) -> None:
        return self.dome.close_slit()

    def is_slit_open(self) -> bool:
        return self.dome.is_slit_open()

    def open_flap(self) -> None:
        return self.dome.open_flap()

    def close_flap(self) -> None:
        return self.dome.close_flap()

    def is_flap_open(self) -> bool:
        return self.dome.is_flap_open()

    def get_metadata(self, request):
        return self.dome.get_metadata(request)
