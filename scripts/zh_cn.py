#!/usr/bin/env python3
"""Generate a Simplified Chinese strings.xml from the upstream English one.

- Keeps every entry with translatable="false" untouched.
- Verifies printf-style placeholders (%s, %1$s, %d, %1$d, %.1f ...) are identical
  between source and translation, aborting on mismatch.
"""
import re
import sys
from pathlib import Path

ZH = {
    # Generic
    "log_in": "登录",
    "log_out": "退出登录",
    "none": "无",
    "connect": "连接",
    "disconnect": "断开连接",
    "unknown_user": "未知用户",
    "connected": "已连接",
    "using_exit_node": "正在使用退出节点 (%s)",
    "not_connected": "未连接",
    "selected": "已选中",
    "offline": "离线",
    "ok": "确定",
    "_continue": "继续",
    "warning": "警告",
    "search": "搜索",
    "search_ellipsis": "搜索...",
    "dismiss": "关闭",
    "no_results": "无结果",
    "back": "返回",
    "clear_search": "清除搜索",
    "off": "关闭",
    "on": "开启",
    "try_again": "重试",
    "cancel": "取消",
    # About
    "version": "版本",
    "about_view_header": "关于 Tailscale",
    "about_view_title": "Tailscale Android 版",
    "acknowledgements": "致谢",
    "privacy_policy": "隐私政策",
    "terms_of_service": "服务条款",
    "about_view_footnotes": "WireGuard 是 Jason A. Donenfeld 的注册商标。\\n\\n© Tailscale Inc. 保留所有权利。\\nTailscale 是 Tailscale Inc. 的注册商标。",
    "managed_by": "管理者",
    # Bug report
    "bug_report_title": "报告问题",
    "bug_report_instructions_prefix": "要报告问题，请&#160;",
    "bug_report_instructions_linktext": "联系我们的支持团队&#160;",
    "bug_report_instructions_suffix": " 并附上下面的标识符。",
    "bug_report_id_desc": "此标识符可帮助我们在诊断日志中找到相关事件。此过程不会共享你的任何个人身份信息。",
    # Settings
    "settings_title": "设置",
    "settings_admin_prefix": "在以下位置管理你的 tailnet 设置：",
    "settings_admin_link": "管理控制台",
    "about_tailscale": "关于 Tailscale",
    "bug_report": "问题报告",
    "use_ts_dns": "使用 Tailscale DNS",
    "internal_debug_options": "内部调试选项",
    # Main
    "exit_node": "退出节点",
    "exit_node_offline": "退出节点离线",
    "running_exit_node": "在此设备上运行",
    "exit_node_offline_mdm_orgname": "%1$s 选择的退出节点当前离线。互联网流量已被阻止。请联系网络管理员获取帮助。",
    "exit_node_offline_mdm": "你的组织选择的退出节点当前离线。互联网流量已被阻止。请联系网络管理员获取帮助。",
    "starting": "正在启动…",
    "connect_to_tailnet_prefix": "再次连接以与",
    "connect_to_tailnet_suffix": " 中的其他设备通信。",
    "welcome_to_tailscale": "欢迎使用 Tailscale",
    "login_to_join_your_tailnet": "登录以加入你的 tailnet 并连接你的设备。",
    "give_permissions": "设置 VPN 连接，即可开始使用 Tailscale。",
    "keyExpiryExplainer": "重新进行身份验证以保持与 Tailscale 的连接。",
    "deviceKeyNeverExpires": "设备密钥永不过期",
    "deviceKeyExpires": "设备密钥将于 %s 过期",
    "deviceKeyExpired": "设备密钥已于 %s 过期",
    "key_expiry_notification_title": "Tailscale 登录即将过期",
    "key_expiry_notification_body": "请重新进行身份验证，以保持此设备与你的 tailnet 的连接。",
    "machine_auth_required": "需要管理员批准",
    "machine_auth_explainer": "此设备必须先获得管理员批准才能连接到 tailnet。",
    "open_admin_console": "打开管理控制台",
    "needs_machine_auth": "需要授权",
    "disable": "禁用",
    "enable": "启用",
    "stop": "停止",
    # Peer details
    "os": "操作系统",
    "key_expiry": "密钥过期时间",
    "tailscale_addresses": "Tailscale 地址",
    # MDM
    "current_mdm_settings": "当前 MDM 设置",
    "mdm_settings": "MDM 设置",
    "mdm_debug_policies_active": "这些值来自此版本中嵌入的调试策略文件，而非来自 MDM 提供商。",
    "managed_by_orgName": "由 %1$s 管理",
    "managed_by_explainer": "你的组织正在此设备上管理 Tailscale。某些功能可能已被系统管理员自定义或隐藏。",
    "managed_by_explainer_orgName": "%1$s 正在此设备上管理 Tailscale。某些功能可能已被系统管理员自定义或隐藏。",
    "open_support": "打开支持页面",
    # State
    "please_login": "需要登录",
    "stopped": "未连接",
    "connect_to_vpn": "连接到 VPN",
    # Time
    "under_a_minute": "不到一分钟",
    "in_x_minutes": "%d 分钟后",
    "in_x_hours": "%d 小时后",
    "in_x_days": "%d 天后",
    "in_x_months": "%d 个月后",
    "in_x_years": "%.1f 年后",
    "ago_x_minutes": "%d 分钟前",
    "ago_x_hours": "%d 小时前",
    "ago_x_days": "%d 天前",
    "ago_x_months": "%d 个月前",
    "ago_x_years": "%.1f 年前",
    # User switcher
    "logout_failed": "当前无法退出登录，请重试。",
    "error": "错误",
    "accounts": "账号",
    "add_account": "添加其他账号",
    "add_account_short": "添加账号",
    "reauthenticate": "重新进行身份验证",
    "switch_user_failed": "无法切换用户，请重试。",
    "add_profile_failed": "无法添加新配置文件，请重试。",
    "invalidCustomUrl": "请输入有效的 URL，格式为 https://server.com",
    "invalidCustomURLTitle": "URL 无效",
    "custom_control_menu": "使用其他服务器",
    "custom_control_menu_desc": "输入其他 Tailscale 服务器或你自建的 Headscale 服务器的 URL。",
    "auth_key_menu": "使用身份验证密钥",
    "auth_key_title": "使用身份验证密钥添加账号",
    "auth_key_explanation": "输入由 Tailscale 管理控制台生成的有效身份验证密钥",
    "auth_key_placeholder": "例如：tskey-auth-mYta1ln3tCNTRL-s3cr3tauthk3yFr0madM1n",
    "invalidAuthKey": "提供的身份验证密钥格式不正确。",
    "invalidAuthKeyTitle": "密钥无效",
    "custom_control_url_title": "自定义控制服务器 URL",
    "auth_key_input_title": "身份验证密钥",
    "delete_tailnet": "删除 tailnet",
    "contact_support": "联系支持人员",
    "request_deletion_nonowner": "所有与移除或删除数据相关的请求均由我们的支持团队处理。要提交请求，请点击下面的“联系支持人员”按钮，在浏览器中打开我们的联系表单。填写表单后，客户支持工程师将直接与你协作提供帮助。",
    "request_deletion_owner_part1": "作为此 tailnet 的所有者，若要将自己从 tailnet 中移除，你可以转让所有权并联系我们的支持团队，或通过管理控制台删除整个 tailnet。如需后者，请前往",
    "request_deletion_owner_part2a": "并查找“删除 tailnet”。",
    "request_deletion_owner_part2b": "所有与移除或删除数据相关的请求均由我们的支持团队处理。要提交请求，请点击下面的“联系支持人员”按钮，在浏览器中打开我们的联系表单。填写表单后，客户支持工程师将直接与你协作提供帮助。",
    # Exit node picker
    "choose_exit_node": "选择退出节点",
    "choose_mullvad_exit_node": "Mullvad 退出节点",
    "best_available": "最佳可用",
    "run_as_exit_node": "作为退出节点运行",
    "run_this_device_as_an_exit_node": "作为退出节点运行？",
    "run_exit_node_explainer": "tailnet 中的其他设备将能够通过此 Android 设备路由其互联网流量。请务必在管理控制台中批准此退出节点，以便其他设备查看它。",
    "run_exit_node_caution": "作为退出节点运行会严重影响电池续航。在按流量计费的数据套餐下，还可能产生大量蜂窝数据费用。不再需要时请务必禁用此功能。",
    "stop_running_as_exit_node": "停止作为退出节点运行",
    "start_running_as_exit_node": "作为退出节点运行",
    "running_as_exit_node": "正在作为退出节点运行",
    "run_exit_node_explainer_running": "tailnet 中的其他设备现在可以通过此 Android 设备路由其互联网流量。请务必在管理控制台中批准此退出节点，以便其他设备查看它。",
    "enabled": "已启用",
    "disabled": "已禁用",
    "exit_node_mdm_orgname": "%1$s 要求你使用退出节点。",
    "exit_node_mdm": "你的组织要求你使用退出节点。",
    # Tailnet lock
    "tailnet_lock": "Tailnet 锁定",
    "tailnet_lock_explainer": "Tailnet 锁定可让网络中的设备在信任协调服务器分发的公钥并建立连接之前，先对其进行验证。",
    "tailnet_lock_enabled": "Tailnet 锁定当前已启用。",
    "tailnet_lock_disabled": "Tailnet 锁定当前未启用。",
    "this_node_has_been_signed": "此节点已由其他设备签名。",
    "this_node_has_not_been_signed": "此节点尚未由其他设备签名。",
    "this_node_is_trusted": "此节点受信任，可以更改 Tailnet 锁定配置。",
    "this_node_is_not_trusted": "此节点不受信任，无法更改 Tailnet 锁定配置。",
    "copy_to_clipboard": "复制到剪贴板",
    "copy": "复制",
    "copied": "已复制",
    "node_key": "节点密钥",
    "tailnet_lock_key": "Tailnet 锁定密钥",
    "node_key_explainer": "用于通过 tailnet 中的其他签名设备对此节点进行签名。",
    "tailnet_lock_key_explainer": "用于授权对 Tailnet 锁定配置的更改。",
    # Bug report screen
    "bug_report_id": "问题报告 ID",
    "learn_more": "了解更多",
    # DNS
    "dns_settings": "DNS 设置",
    "using_tailscale_dns": "正在使用 Tailscale DNS",
    "this_device_is_using_tailscale_to_resolve_dns_names": "此设备正在使用 Tailscale 解析 DNS 名称。",
    "resolvers": "解析器",
    "search_domains": "搜索域",
    "not_running": "未运行",
    "tailscale_is_not_running_this_device_is_using_the_system_dns_resolver": "Tailscale 未运行。此设备正在使用系统的 DNS 解析器。",
    "this_device_is_using_the_system_dns_resolver": "此设备正在使用系统 DNS 解析器。",
    "not_using_tailscale_dns": "未使用 Tailscale DNS",
    "allow_lan_access": "允许局域网访问",
    "countries": "个国家",
    "cities_available": "个可用城市",
    # MDM manifest
    "prevents_the_user_from_disconnecting_tailscale": "阻止用户断开 Tailscale 连接。",
    "force_enabled_connection_toggle": "强制启用连接开关",
    "exit_node_id": "退出节点 ID",
    "forces_the_tailscale_client_to_always_use_the_exit_node_with_the_given_id": "强制 Tailscale 客户端始终使用具有给定 ID 的退出节点。",
    "managed_by_organization_name": "管理者 - 组织名称",
    "managed_by_caption": "管理者 - 说明文字",
    "managed_by_url": "管理者 - URL",
    "shows_a_button_to_open_support_resources_next_to_the_organization_name": "在组织名称旁显示一个用于打开支持资源的按钮。",
    "shows_the_given_caption_next_to_the_organization_name_in_the_client": "在客户端的组织名称旁显示指定的说明文字。",
    "shows_the_given_organization_name_in_the_client": "在客户端显示指定的组织名称。",
    "the_tailnet_policy_allows_the_organization_to_specify_a_tailnet": "Tailnet 策略允许组织指定一个 tailnet，其身份提供方将用于登录页面。如果策略值以 required: 为前缀，Tailscale 将强制使用该身份提供方，且不允许使用其他方式登录。",
    "required_suggested_tailnet": "必需/建议的 Tailnet",
    "custom_control_server_url": "自定义控制服务器 URL",
    "use_this_field_to_specify_a_custom_coordination_server_url_such_as_a_headscale_instance": "使用此字段指定自定义协调服务器 URL，例如 Headscale 实例。",
    "hidden_network_devices": "隐藏的网络设备",
    "hides_the_specified_categories_of_network_devices_from_the_devices_list_in_the_client": "在客户端的设备列表中隐藏指定类别的网络设备。",
    "allow_lan_access_when_using_an_exit_node": "使用退出节点时允许局域网访问",
    "enable_posture_checking": "启用设备状态检查",
    "device_serial_number": "运行 Tailscale 的设备序列号",
    "device_serial_number_descr": "允许管理员通过 MDM 将设备序列号传递给 Tailscale 客户端。",
    "use_tailscale_dns_settings": "使用 Tailscale DNS 设置",
    "use_tailscale_subnets": "使用 Tailscale 子网",
    "allow_incoming_connections": "允许传入连接",
    "exit_node_picker_visibility": "退出节点选择器可见性",
    "shows_or_hides_the_exit_node_picker_in_the_main_view_of_the_app": "在应用主视图中显示或隐藏退出节点选择器。",
    "shows_or_hides_the_tailnet_lock_configuration_ui": "显示或隐藏 Tailnet 锁定配置界面。",
    "manage_tailnet_lock_visibility": "管理 Tailnet 锁定的可见性",
    "shows_or_hides_the_ui_to_run_the_android_device_as_an_exit_node": "显示或隐藏用于将此 Android 设备作为退出节点运行的界面。",
    "run_as_exit_node_visibility": "作为退出节点运行的可见性",
    "defines_an_auth_key_that_will_be_used_for_login": "定义将用于登录的身份验证密钥。",
    "auth_key": "身份验证密钥",
    "skips_the_intro_page_shown_to_users_that_open_the_app_for_the_first_time": "跳过首次打开应用时显示的介绍页面",
    "onboarding_flow": "跳过新手引导流程",
    # Permissions
    "permissions": "权限",
    "permission_write_external_storage": "存储",
    "permission_write_external_storage_needed": "我们需要存储权限才能通过 Taildrop 接收文件。",
    "permission_post_notifications": "通知",
    "permission_post_notifications_needed": "我们使用通知来帮助你排查连接故障，或在你需要重新验证网络之前提醒你。常驻状态通知默认关闭，可在系统设置中开启。",
    "open_notification_settings": "前往通知设置",
    "notification_settings_explanation": "常驻状态通知默认关闭，可在系统设置中开启。",
    "taildrop_dir": "Taildrop 目录",
    "taildrop_dir_access": "Taildrop 目录访问权限",
    "permission_taildrop_dir": "授予 Tailscale 访问某个文件夹的权限，以便下载他人通过 Taildrop 发送给你的文件。",
    "dir_access": "目录访问权限",
    "pick_dir": "选择其他目录",
    # Share
    "share": "使用 Taildrop 发送",
    "share_device_not_connected": "无法与此设备共享文件。此设备当前未连接到 tailnet。",
    "no_files_to_share": "没有可共享的文件",
    "file_count": "%1$s 个文件",
    "connect_to_your_tailnet_to_share_files": "连接到你的 tailnet 以共享文件。",
    "my_devices": "我的设备",
    "taildrop_recently_used": "最近使用",
    "taildrop_all_devices": "所有设备",
    "no_devices_to_share_with": "你的 tailnet 中没有可共享的设备",
    "taildrop_share_failed": "Taildrop 失败。部分文件未共享，请重试。",
    "taildrop_sending": "正在发送",
    "taildrop_share_failed_short": "失败",
    # Error dialogs
    "logout_failed_title": "退出登录失败",
    "switch_user_failed_title": "无法切换用户",
    "add_profile_failed_title": "无法添加配置文件",
    "share_device_not_connected_title": "未连接",
    "taildrop_share_failed_title": "Taildrop 失败",
    # Intro
    "getStarted": "开始使用",
    "welcome1": "Tailscale 是一种网格 VPN，用于安全地连接你的设备。",
    "welcome2": "所有连接都是设备到设备的，因此我们不会看到你的数据。我们会收集和使用你的电子邮件地址、姓名，以及你的设备名称、操作系统版本和 IP 地址，以帮助你连接设备和管理设置。我们会在你连接到网络时记录日志。",
    "scan_to_connect_to_your_tailnet": "扫描此二维码以登录你的 tailnet",
    "enter_code_to_connect_to_tailnet": "或在管理控制台的“计算机 > 添加设备”部分输入以下代码：",
    # Intent handling
    "vpn_is_not_ready_to_start": "VPN 尚未就绪，无法启动",
    "tailscale_is_not_setup": "Tailscale 尚未设置",
    "no_peers_found": "未找到任何设备",
    "no_peers_with_name_found": "未找到名为 %1$s 的设备",
    "multiple_peers_with_name_found": "找到多个名为 %1$s 的设备",
    "peer_with_name_is_not_an_exit_node": "名为 %1$s 的设备不是退出节点",
    "use_exit_node_intent_failed": "使用退出节点请求失败",
    "use_exit_node_intent_timed_out": "切换退出节点超时",
    "use_exit_node_intent_not_applied": "退出节点更改未生效",
    "use_exit_node_intent_unknown_error": "退出节点更改失败",
    # IPNReceiver
    "title_connection_failed": "Tailscale 连接失败",
    "body_open_tailscale": "点此打开 Tailscale。",
    # Notification channels
    "taildrop_file_transfers": "Taildrop 文件传输",
    "vpn_status": "VPN 状态",
    "vpn_start": "VPN 启动",
    "notifications_delivered_when_user_interaction_is_required_to_establish_the_vpn_tunnel": "当需要用户交互才能建立 VPN 隧道时发送的通知。",
    "optional_notifications_which_display_the_status_of_the_vpn_tunnel": "用于显示 VPN 隧道状态的可选通知。",
    "notifications_delivered_when_a_file_is_received_using_taildrop": "通过 Taildrop 收到文件时发送的通知。",
    "health_channel_name": "错误和警告",
    "health_channel_description": "此通知类别用于发送重要状态通知，应保持启用。例如，用于通知你影响互联网连接的错误或警告。",
    "key_expiry_channel_name": "密钥过期",
    "key_expiry_channel_description": "当你的 Tailscale 设备密钥即将过期时发送通知。",
    "copy_ip_address": "复制 IP 地址",
    "ping": "Ping",
    "relayed_connection": "中继连接 (%1$s)",
    "direct_connection": "直连",
    "peer_relayed_connection": "对等设备中继连接",
    "pinging_node_name": "正在 Ping %1$s",
    "pingFailed": "Ping 失败",
    "an_unknown_error_occurred_please_try_again": "发生未知错误，请重试。",
    "request_timed_out_make_sure_that_is_online": "请求超时。请确保“%1$s”在线。",
    "split_tunneling": "应用分流",
    "your_current_selection_will_be_cleared": "你当前的选择将被清除。",
    "filter_apps_allowed_to_access_tailscale": "筛选允许访问 Tailscale 的应用。",
    "selected_apps_will_access_the_internet_directly_without_using_tailscale": "你选择的应用将不使用 Tailscale，直接访问互联网。",
    "selected_apps_will_access_tailscale": "仅你选择的应用可以访问 Tailscale。",
    "count_excluded_apps": "已排除的应用 (%1$s)",
    "count_included_apps": "已包含的应用 (%1$s)",
    "certain_apps_are_not_routed_via_tailscale": "此设备上某些应用未通过 Tailscale 路由。此设置由你的组织管理，你无法更改。有关更多信息，请联系网络管理员。",
    "only_specific_apps_are_routed_via_tailscale": "此设备上仅特定应用通过 Tailscale 路由。此设置由你的组织管理，你无法更改。有关更多信息，请联系网络管理员。",
    "switch_to_select_to_include": "切换为包含模式",
    "switch_to_select_to_exclude": "切换为排除模式",
    "switch_warning_dialog_title": "所选应用将被重置",
    "switch_warning_dialog_description": "切换筛选模式后，你之前选择的所有应用都将被重置。请确认这是你的本意。",
    "specifies_a_list_of_apps_that_will_be_excluded_from_tailscale_routes_and_dns_even_when_tailscale_is_running_all_other_apps_will_use_tailscale": "指定即使 Tailscale 正在运行时也不使用其路由和 DNS 的应用列表。所有其他应用将使用 Tailscale。",
    "specifies_a_list_of_apps_that_will_always_use_tailscale_routes_and_dns_when_tailscale_is_running_all_other_apps_won_t_use_tailscale_if_this_value_is_non_empty": "指定在 Tailscale 运行时始终使用其路由和 DNS 的应用列表。如果此值非空，所有其他应用将不使用 Tailscale。",
    "included_packages": "包含的应用",
    "excluded_packages": "排除的应用",
    # Mullvad
    "enable_in_the_admin_console": "在管理控制台中启用",
    "mullvad_info_explainer": "在管理控制台启用 Mullvad VPN 后，你就可以使用 Mullvad 的全球服务器网络作为退出节点来加密和路由你的流量。",
    "mullvad_info_title": "Mullvad VPN 未配置",
    "the_mullvad_vpn_logo": "Mullvad VPN 标志",
    "health_warnings": "运行状况警告",
    "no_issues_found": "未发现问题",
    "tailscale_is_operating_normally": "Tailscale 运行正常。",
    # Multiple VPN
    "vpn_permission_denied": "VPN 权限被拒绝",
    "multiple_vpn_explainer": "一次只能激活一个 VPN，看来另一个 VPN 已在运行。启动 Tailscale 前，请先禁用其他 VPN。",
    "go_to_settings": "前往设置",
    "subnet_routes": "子网路由",
    "run_as_subnet_router_header": "向未运行 Tailscale 的计算机通告路由，使其在 tailnet 中可用。路由必须在管理控制台中批准。",
    "open_kb_article": "打开知识库文章",
    "delete_route": "删除路由",
    "edit_route": "编辑路由",
    "enter_valid_route": "请输入 CIDR 格式的 IPv4 或 IPv6 路由。",
    "advertised_routes": "已通告的路由",
    "no_advertised_routes": "无通告的路由",
    "add_new_route": "添加路由",
    "invalid_route": "路由无效",
    "valid_route": "路由有效",
    "route_help_text": "例如 192.168.1.0/24",
    "run_as_subnet_router": "作为子网路由器运行",
    "use_tailscale_subnets_subtitle": "根据网络规则路由流量。某些网络需要此功能才能访问不以 100.x.y.z 开头的 IP 地址。",
    "subnet_routing": "子网路由",
    "client_remote_logging_enabled": "远程客户端日志",
    "client_remote_logging_enabled_subtitle": "是否上传调试和选择加入的流量日志。",
    "client_remote_logging_enabled_subtitle_mdm": "受远程管理的设备始终启用客户端日志。",
    "client_remote_logging_disable_confirm_title": "禁用远程客户端日志？",
    "client_remote_logging_disable_confirm_message": "禁用远程客户端日志将导致网络流量日志（如果已启用且为你的 tailnet 管理员所要求）失效，并使 Tailscale 支持人员无法帮助排查此设备的问题。",
    "client_remote_logging_disable_confirm_button": "是，禁用",
    "specifies_a_device_name_to_be_used_instead_of_the_automatic_default": "指定要使用的设备名称，以替代自动生成的默认名称。",
    "hostname": "主机名",
    "failed_to_save": "保存失败",
    # Fallback VPN
    "vpn_permission_needed": "需要 VPN 权限",
    "vpn_explainer": "Tailscale 需要 VPN 访问权限，但你的设备似乎可能不显示 VPN 设置。如果你正在使用其他 VPN 应用或存在工作策略，请先禁用它们，然后重试。",
    # Taildrop dir picker
    "taildrop_directory_picker_title": "Taildrop 目录",
    "taildrop_directory_picker_body": "你尚未为传入的 Taildrop 传输选择目录。请选择或创建目标目录。",
    "taildrop_directory_picker_info": "什么是 Taildrop？",
    "taildrop_directory_picker_button": "打开目录选择器",
    # Taildrop notifications
    "taildrop_link_received": "已收到 Taildrop 链接",
    "taildrop_text_received": "已收到 Taildrop 文本",
    "taildrop_file_received": "已收到 Taildrop 文件",
    "taildrop_tap_to_open": "点按打开",
    "taildrop_tap_to_copy": "点按复制",
    "taildrop_saved_in_directory": "已保存到 Taildrop 目录",
    "taildrop_received_sheet_title": "通过 Taildrop 接收",
    "taildrop_pending_count": "已收到 %1$d 个 Taildrop 项目",
    "taildrop_copied_to_clipboard": "已复制到剪贴板",
    "taildrop_done": "完成",
    "taildrop_dismiss": "关闭",
    "taildrop_open_folder": "打开 Taildrop 文件夹",
    # Hardware attestation
    "enable_hardware_attestation": "启用硬件证明",
    "use_hardware_backed_keys_to_bind_node_identity_to_the_device": "使用硬件支持的密钥将节点身份绑定到设备",
    # Pinned favorites
    "pinned_devices": "已置顶的设备",
    # Device dropdown
    "pin_device": "置顶设备",
    "unpin_device": "取消置顶",
    "copy_magic_dns_address": "复制 MagicDNS 主机名",
    "copy_ipv4_address": "复制 IPv4",
    "copy_ipv6_address": "复制 IPv6",
    # Shortcuts
    "shortcut_connect_short": "连接",
    "shortcut_connect_long": "连接到 Tailscale",
    "shortcut_disconnect_short": "断开连接",
    "shortcut_disconnect_long": "从 Tailscale 断开连接",
}

PLACEHOLDER = re.compile(r"%(?:[1-9]\$)?(?:[-+#0 ]*\d*(?:\.\d+)?)?[sdfoXxeEgGcu%]")


def placeholders(s):
    return sorted(PLACEHOLDER.findall(s))


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    text = src.read_text(encoding="utf-8")
    errors = []

    def repl(m):
        head, name, tail = m.group(1), m.group(2), m.group(3)
        if 'translatable="false"' in head or name not in ZH:
            return m.group(0)
        value = ZH[name]
        if placeholders(tail) != placeholders(value):
            errors.append(f"{name}: source {placeholders(tail)} vs translation {placeholders(value)}")
        return f"{head}{name}\"{tail and ''}\">{value}</string>" if False else f'<string name="{name}">{value}</string>'

    result = re.sub(r'<string name="([^"]+)"[^>]*>(.*?)</string>',
                    lambda m: repl_simple(m), text, flags=re.S)
    if errors:
        print("PLACEHOLDER MISMATCH:")
        print("\n".join(errors))
        sys.exit(1)
    # Count translated entries
    translated = len(re.findall(r'<string name="([^"]+)"', result))
    out.write_text(result, encoding="utf-8")
    print(f"OK: wrote {out}, {translated} strings, {len(errors)} placeholder errors")


def repl_simple(m):
    whole = m.group(0)
    name = m.group(1)
    tail = m.group(2)
    if name not in ZH:
        return whole
    # keep translatable=false untouched
    if "translatable=" in whole and 'translatable="false"' in whole:
        return whole
    value = ZH[name]
    if placeholders(tail) != placeholders(value):
        raise SystemExit(f"PLACEHOLDER MISMATCH {name}: {placeholders(tail)} vs {placeholders(value)}")
    # preserve the opening tag attributes exactly, replace only inner content
    open_end = whole.index(">") + 1
    return whole[:open_end] + value + "</string>"


if __name__ == "__main__":
    main()
