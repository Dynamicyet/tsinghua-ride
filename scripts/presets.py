"""三个时段：HDRI、仰角调整(整张天空倾斜)、太阳目标方位(正北顺时针)、季节。TS 端读 assets/presets.json"""
PRESETS={
 'dusk':dict(name='秋日傍晚',hdr='kloppenheim_06_puresky',tilt=0,az=232,season='autumn',gain=.36,sunE=(11.0,8.2,4.7),soft=21,vivid=.32,**{'raise':(4.6,18.5)}),
 'morning':dict(name='晴朗上午',hdr='kloofendal_48d_partly_cloudy_puresky',tilt=-9,az=138,season='green'),
 'snow':dict(name='宁静雪天',hdr='snow_field_puresky',tilt=0,az=200,season='snow')}
