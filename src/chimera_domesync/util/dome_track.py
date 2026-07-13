# SPDX-FileCopyrightText: 2010-2012 John Kielkopf, Jeff Hay and Karen Collins <kielkopf@louisville.edu>
# SPDX-FileCopyrightText: 2015-present William Schoenell <wschoenell@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Adapted from PyDome (dome_track.py, version 1.1, April 19, 2012).
#
# PyDome is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# PyDome is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# See licenses/DOMETRACK.rst for the original notice.

"""Iteratively solve for the azimuth of the dome given the telescope RA/Dec."""

from math import atan2, cos, pi, radians, sin, sqrt

from chimera.util.coord import Coord, CoordUtil
from chimera.util.position import Position


class AzimuthModel:
    """
    Dome azimuth model for a German equatorial mount.

    Computes the dome azimuth that keeps the telescope optical axis
    centered on the dome slit, correcting for the offset of the optical
    tube from the dome center.

    All lengths (dome_radius, mount_dec_height, mount_dec_length,
    mount_dec_offset) must be given in the same (arbitrary) unit.
    """

    def __init__(
        self,
        site_latitude: float,
        dome_radius: float,
        mount_dec_height: float,
        mount_dec_length: float,
        mount_dec_offset: float,
    ):
        # site latitude in degrees
        self.site_latitude = site_latitude
        self.dome_radius = dome_radius
        self.mount_dec_height = mount_dec_height
        self.mount_dec_length = mount_dec_length
        self.mount_dec_offset = mount_dec_offset

    def solve_dome_azimuth(
        self, ra: float, dec: float, lst: float, nloops: int = 10
    ) -> float:
        """
        Solve for the dome azimuth given the telescope position.

        @param ra: telescope right ascension in hours.
        @param dec: telescope declination in degrees.
        @param lst: local sidereal time in radians.
        @param nloops: number of iterations of the convergence loop.

        @return: dome azimuth in degrees (N=0, E=90, S=180, W=270).
        """

        # Find the altitude and azimuth of the current pointing
        # This should be valid in either hemisphere
        alt, az = Position.ra_dec_to_alt_az(ra, dec, self.site_latitude, lst)
        telaz, telalt = radians(az), radians(alt)
        ha = float(CoordUtil.ra_to_ha(Coord.from_h(ra), Coord.from_r(lst)).to_r())

        lat = radians(self.site_latitude)

        # Find the reference point on the optical axis in dome coordinates
        # z: vertical
        # y: north - south
        # x: east - west
        # theta: altitude of the polar axis from the horizontal plane
        # phi: rotation of dec axis about polar axis

        # Meaning of x and y compared to sky depends on the hemisphere!
        # z: always + up
        # y: always + toward N for +lat or S for -lat
        # x: maintains right-handed coordinate system with z and y
        #  thus x is + to E for +lat and to W for -lat
        # theta: always positive from the horizontal plane to the pole
        # phi: rotation about polar axis
        #  and is +90 for a horizontal axis with OTA toward +x
        #  and is   0 for OTA over mount with dec axis counterweight down
        #  and is -90 for a horizontal axis with OTA toward -x

        # We have a German equatorial and the origin changes with ha
        # Assign phi based on an assumption about the basis derived from the ha
        phi = ha

        # Assign theta
        theta = abs(lat)

        # Find the dome coordinates of the OTA reference point for a German
        # equatorial. This works in either hemisphere.
        x0 = self.mount_dec_length * sin(phi)
        y0 = -self.mount_dec_length * cos(phi) * sin(theta) + self.mount_dec_offset
        z0 = self.mount_dec_length * cos(phi) * cos(theta) + self.mount_dec_height

        # (x,y,z) is on the optical axis
        # Iterate to make this point also lie on the dome surface
        # Begin iteration assuming the zero point is at the center of the dome
        # Telescope azimuth is measured from the direction to the pole

        d = 0.0
        r = self.dome_radius

        telaz2 = telaz
        telalt2 = telalt

        if lat <= 0.0:
            telaz2 = telaz - pi
            # between (0, 2pi):
            if telaz2 > 2 * pi:
                telaz2 -= 2 * pi
            elif telaz2 < 0:
                telaz2 += 2 * pi

        # Iterate for convergence
        x = y = 0.0
        for _ in range(nloops):
            d -= r - self.dome_radius
            rp = self.dome_radius + d
            x = x0 + rp * cos(telalt2) * sin(telaz2)
            y = y0 + rp * cos(telalt2) * cos(telaz2)
            z = z0 + rp * sin(telalt2)
            r = sqrt(x * x + y * y + z * z)

            # Repeat the calculation correcting the assumed OTA path length
            # each time. This converges quickly, so just do a few loops and
            # assume it is ok.

        # Use (x,y,0) from the iteration to find the azimuth of the dome
        # Azimuth is N (0), E (90), S (180), W (270) in both hemispheres
        # However x and y are different in the hemispheres so we fix that here

        zeta = atan2(x, y)
        if (zeta > -2.0 * pi) and (zeta < 2.0 * pi):
            if lat <= 0.0:
                zeta += pi
        else:
            zeta = telaz

        if zeta < 0:
            zeta += 2 * pi
        elif zeta > 2 * pi:
            zeta -= 2 * pi

        return zeta * 180.0 / pi
