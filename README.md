# Domesync

Chimera plugin for dome azimuth synchronization with German equatorial mounts.

This plugin creates a meta-dome, which acts like a normal dome, but translates
the azimuth of a German equatorial mount to the dome azimuth needed to have the
telescope placed right on the dome slit. The azimuth solver is adapted from
[PyDome](http://www.astro.louisville.edu/) (see `licenses/DOMETRACK.rst`).

This is a plugin for the [Chimera observatory control system](https://github.com/astroufsc/chimera).

## Installation

```bash
pip install -U git+https://github.com/astroufsc/chimera-domesync.git
```

## Usage

This plugin needs the geometrical parameters of the dome-telescope
configuration. These parameters are `dome_radius`, `mount_dec_height`,
`mount_dec_length` and `mount_dec_offset`, which are R, Zdome0, r and Xdome0,
respectively (all lengths in the same unit):

![Dome synchronization geometry](https://github.com/astroufsc/chimera-domesync/raw/master/docs/DomeSynchronisation.png)

## Configuration Example

Add the following to your `chimera.config` file. The meta-dome `DomeSync` must
be the first dome on the `domes` configuration parameter and is the one that
tracks the telescope; the real dome stays in stand mode:

```yaml
domes:
    - name: ds
      type: DomeSync
      mode: Track
      dome: /FakeDome/fake
      telescope: /Telescope/0
      site: /Site/0
      dome_radius: 147
      mount_dec_height: 0
      mount_dec_length: 49.2
      mount_dec_offset: 0

    - name: fake
      type: FakeDome
      mode: Stand
```


## Development

### Setup Development Environment

```bash
# Clone the repository
git clone https://github.com/astroufsc/chimera-domesync.git
cd chimera-domesync

# Install dependencies
uv sync

# Install pre-commit hooks
uv run pre-commit install --install-hooks
```

### Running Tests

```bash
uv run pytest
```

### Code Quality

This project uses:
- [Ruff](https://docs.astral.sh/ruff/) for linting and formatting
- [pre-commit](https://pre-commit.com/) for automated checks

```bash
# Run linter
uv run ruff check

# Run formatter
uv run ruff format

# Run all pre-commit hooks
uv run pre-commit run --all-files
```

## License

GPL-2.0-or-later

## Contact

For more information, contact us on chimera's discussion list:
https://groups.google.com/forum/#!forum/chimera-discuss

Bug reports and patches are welcome and can be sent over our GitHub page:
https://github.com/astroufsc/chimera-domesync
