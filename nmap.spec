%define _disable_ld_no_undefined 1
%define _disable_lto 1
%define _disable_rebuild_configure 1

Summary:	Network exploration tool and security scanner
Name:		nmap
Epoch:		1
Version:	7.993
Release:	2
License:	GPLv2
Group:		Networking/Other
Url:		https://nmap.org/
Source0:	http://download.insecure.org/nmap/dist/%{name}-%{version}.tar.bz2
Source2:	nmap.rpmlintrc
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	slibtool
BuildRequires:	make
BuildRequires:	pkgconfig(libpcap)
BuildRequires:	pkgconfig(libpcre2-8)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(libssh2)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(lua)
%rename	%{name}-ndiff
%rename	%{name}-frontend

%description
Nmap is a utility for network exploration or security auditing. It supports
ping scanning (determine which hosts are up), many port scanning techniques
(determine what services the hosts are offering), and TCP/IP fingerprinting
(remote host operating system identification). Nmap also offers flexible target
and port specification, decoy scanning, determination of TCP sequence
predictability characteristics, sunRPC scanning, reverse-identd scanning, and
more.

%prep
%autosetup -p1

# System Lua is 5.5. Upstream still requires 5.4 exactly, then falls back
# to the bundled copy. autoconf below regenerates configure.
sed -i 's/LUA_VERSION_NUM != 504/LUA_VERSION_NUM < 504 || LUA_VERSION_NUM > 505/g' configure.ac
sed -i 's/for lua version == 504/for lua version 5.4 or 5.5/' configure.ac
# ncat compiles its Lua support with the bundled headers even when it
# links liblua. Lua 5.5 makes luaL_openlibs a macro, so those headers
# leave an undefined symbol.
sed -i 's|LUA_CFLAGS += -DHAVE_LUA=1 -I\.\./liblua|LUA_CFLAGS += -DHAVE_LUA=1|' ncat/Makefile.in
# Lua 5.5 added an unsigned hash seed to lua_newstate.
sed -i 's/lua_newstate(restricted_alloc, alloc_state)/lua_newstate(restricted_alloc, alloc_state, luaL_makeseed(NULL))/' nse_main.cc
# Lua 5.5 dropped the lua_numbertointeger macro from the public headers.
sed -i '/#include "nse_utility.h"/a\
#ifndef lua_numbertointeger\
#define lua_numbertointeger(n,p) \\\
	((n) >= (LUA_NUMBER)(LUA_MININTEGER) \&\& \\\
	 (n) < -(LUA_NUMBER)(LUA_MININTEGER) \&\& \\\
		(*(p) = (LUA_INTEGER)(n), 1))\
#endif' nse_utility.cc

autoconf -f

# (tpg) remove bundled libs
rm -rf libpcap libpcre macosx mswin32 libssh2 libz

# lib64 fix
perl -pi -e "s|/lib\b|/%{_lib}|g" configure*

%build
# The configure macro passes --disable-static. Bundled libdnet is linked
# as src/.libs/libdnet.a, which libtool creates only when static libs are on.
%configure \
	--without-nmap-update \
	--without-zenmap \
	--without-ndiff \
	--with-libpcap=yes \
	--with-liblua=yes \
	--with-libz=yes \
	--with-libpcre=yes \
	--with-libssh2=yes \
	--enable-static

%make_build

%install
%make_install nmapdatadir=%{_datadir}/nmap STRIP=/bin/true

install -m0644 docs/zenmap.1 %{buildroot}%{_mandir}/man1/

rm -f %{buildroot}%{_datadir}/applications/*.desktop
rm -f %{buildroot}%{_datadir}/ncat/ca-bundle.crt
rmdir %{buildroot}%{_datadir}/ncat
rm -f %{buildroot}%{_bindir}/uninstall_*

%find_lang %{name} --with-man

%files -f %{name}.lang
%doc HACKING docs/README docs/nmap.usage.txt
%{_bindir}/%{name}
%{_bindir}/ncat
%{_bindir}/nping
%{_datadir}/%{name}
%{_mandir}/man1/nmap.*
%{_mandir}/man1/ncat.*
%{_mandir}/man1/nping.*
%{_mandir}/man1/zenmap.*
