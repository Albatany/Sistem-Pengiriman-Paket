class PengirimanError(Exception):
    pass


class ValidasiError(PengirimanError):
    pass


class PaketTidakDitemukanError(PengirimanError):
    pass


class TransisiStatusError(PengirimanError):
    pass


class PenyimpananError(PengirimanError):
    pass


class LoginGagalError(PengirimanError):
    pass
