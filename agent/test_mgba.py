from mgba._pylib import ffi, lib
import mgba
print(mgba.__file__)
core = lib.mCoreCreate(lib.mPLATFORM_GBA)
print("core:", core)
print("init:", core.init)

success = core.init(core)
print("init success:", success)