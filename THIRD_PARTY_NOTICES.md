# Third-party notices

The tooling in this repo (skills, helpers, docs) is MIT licensed (see `LICENSE`). The demo in
`examples/g1-twist2-head-mount/` includes reference geometry made by others, used only to show the fit of the mount:

## Unitree G1 head mesh
`examples/g1-twist2-head-mount/sw2026/reference/G1_head_link.SLDPRT` (and the head inside `step/G1_head_mount_assembly.step`)
is derived from the G1 robot description in [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros),
licensed under the BSD 3-Clause License:

> Copyright (c) 2016-2022, HangZhou YuShu TECHNOLOGY CO.,LTD. ("Unitree Robotics")
> All rights reserved.
>
> Redistribution and use in source and binary forms, with or without modification, are permitted provided that the
> following conditions are met:
> 1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
> 2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following
>    disclaimer in the documentation and/or other materials provided with the distribution.
> 3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products
>    derived from this software without specific prior written permission.
>
> THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
> INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
> DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
> SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
> LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
> CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
> SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## TWIST2 neck
`examples/g1-twist2-head-mount/sw2026/reference/TWIST2_neck.SLDPRT`, `head_screws_M4.SLDPRT`, `head_spacers.SLDPRT` (and the
neck inside the assembly STEP) are derived from the open-source hardware design of
[TWIST2](https://yanjieze.com/projects/TWIST2/) by Yanjie Ze et al. The TWIST2 code repository
([amazon-far/TWIST2](https://github.com/amazon-far/TWIST2)) is MIT licensed, "Copyright (c) 2025 Yanjie Ze", and the project
states that everything, including the hardware design, is open-sourced. The 3D print files are distributed from the project
page and carry no separate licence statement; they are included here on the understanding that the project's MIT licence
covers them. If you are an author and see it differently, please open an issue and they will be removed.
