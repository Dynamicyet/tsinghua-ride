"""三个时段：HDRI、仰角调整(整张天空倾斜)、太阳目标方位(正北顺时针)、季节。TS 端读 assets/presets.json"""
PRESETS={
 'dusk':dict(name='秋日傍晚',hdr='table_mountain_2_puresky',tilt=0,az=232,season='autumn',warm=(1.36,.97,.52),anti=(1.16,.98,.86),**{'raise':(7.3,15.5)},cloud=(2.3,1.98,1.5),sun=(2.35,2.05,1.95)),
 'morning':dict(name='晴朗上午',hdr='kloofendal_48d_partly_cloudy_puresky',tilt=-9,az=138,season='green'),
 'snow':dict(name='宁静雪天',hdr='snow_field_puresky',tilt=0,az=200,season='snow')}
