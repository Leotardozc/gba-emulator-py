import pytest

from pyboy_advance.memory.backup import BackupStorage
from pyboy_advance.memory.constants import BackupStorageType


def send_command(flash, command):
    flash.write_8(0x5555, 0xAA)
    flash.write_8(0x2AAA, 0x55)
    flash.write_8(0x5555, command)


def select_bank(flash, bank):
    send_command(flash, 0xB0)
    flash.write_8(0x0000, bank)


def write_byte(flash, address, value):
    send_command(flash, 0xA0)
    flash.write_8(address, value)


def erase_sector(flash, address):
    send_command(flash, 0x80)
    flash.write_8(0x5555, 0xAA)
    flash.write_8(0x2AAA, 0x55)
    flash.write_8(address, 0x30)


@pytest.mark.parametrize("bank", [0, 1])
def test_erase_sector_only_affects_the_selected_bank(bank):
    flash = BackupStorage(BackupStorageType.FLASH_128).flash
    other_bank = 1 - bank
    for b in (0, 1):
        select_bank(flash, b)
        write_byte(flash, 0x3000, 0x42)
        write_byte(flash, 0x4000, 0x43)

    select_bank(flash, bank)
    erase_sector(flash, 0x3000)

    assert flash.read_8(0x3000) == 0xFF
    assert flash.read_8(0x4000) == 0x43  # the next sector is untouched
    select_bank(flash, other_bank)
    assert flash.read_8(0x3000) == 0x42
